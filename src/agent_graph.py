from typing import TypedDict, List, Dict, Any, Annotated
import operator
import json
import os
from langchain_core.messages import BaseMessage, SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

from src.retriever import Retriever
from src.optimizer import calculate_optimal_recipe
from src.guardrails import check_chemical_guardrails
from src.schema import Material

# --- State Definition ---
class AgentState(TypedDict):
    input_query: str
    messages: Annotated[List[BaseMessage], operator.add]
    intent: str # 'inquiry', 'optimize', 'bad_idea'
    extracted_constraints: Dict[str, Any]
    candidates: List[Material]
    recipe_result: Dict[str, Any]
    safety_check: Dict[str, Any]
    final_answer: str

# --- Nodes ---

class DrZhangNodes:
    def __init__(self):
        # Use Qwen-Plus (or env model) via OpenAI Compatibility
        model_name = os.environ.get("MODEL_NAME", "qwen-plus")
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.retriever = Retriever()

    def analyze_node(self, state: AgentState):
        """Analyze intent and extract constraints."""
        query = state['input_query']
        
        # Enhanced Prompt for Intelligent Intent Classification
        system_prompt = (
            "You are a chemical expert assistant. Analyze the user query to determine the Intent."
            "\n\nIntents descriptions:"
            "\n- 'chit_chat': User is greeting, asking identity, or making small talk (e.g., 'Who are you?', 'Hello'). No technical processing needed."
            "\n- 'guardrail_check': User PROPOSES a specific chemical application that might be dangerous (e.g., 'I want to use HDPE for shrink film', 'recycled materials for milk bags')."
            "\n- 'optimize': User asks for a recipe, cost optimization, or finding the cheapest material."
            "\n- 'inquiry': General knowledge questions, market price inquiries, or property lookups."
            "\n\nOutput strictly valid JSON with keys: "
            "\n- 'intent': One of ['inquiry', 'optimize', 'guardrail_check', 'chit_chat']"
            "\n- 'constraints': A dict strictly containing keys: 'target_price' (number), 'material_type' (str), 'is_shrink_film' (bool)."
        )
        
        # Using the LLM to Parse
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=query)
        ])
        
        try:
            # Clean potential markdown backticks from LLM output
            content = response.content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.endswith("```"):
                content = content[:-3]
            
            analysis = json.loads(content.strip())
        except Exception as e:
            # Fallback only if JSON is invalid, defaulting to inquiry
            print(f"JSON Parse Error: {e}. Raw content: {response.content}")
            analysis = {"intent": "inquiry", "constraints": {}}

        return {
            "intent": analysis.get("intent", "inquiry"),
            "extracted_constraints": analysis.get("constraints", {})
        }

    def retrieve_node(self, state: AgentState):
        """Fetch candidate materials."""
        query = state['input_query']
        intent = state.get('intent', 'inquiry')
        
        # Skip retrieval for chit_chat to save time/tokens
        if intent == 'chit_chat':
            return {"candidates": []}

        constraints = state.get("extracted_constraints", {})
        
        # Use hybrid retrieval: Semantic Search + Constraints
        candidates = self.retriever.find_candidates(
            query_text=query,
            max_price=constraints.get("target_price")
        ) 
        return {"candidates": candidates}

    def optimize_node(self, state: AgentState):
        """Run the PuLP optimization."""
        candidates = state['candidates']
        constraints = state['extracted_constraints']
        target_price = constraints.get('target_price', 9500)
        
        # We assume specific optimization logic here: 
        # "Find cheapest mix with at least 20% shrink/LDPE if target is shrink film"
        # In a real app, constraints would be more dynamic.
        
        result = calculate_optimal_recipe(
            candidates, 
            target_cost=target_price,
            min_shrink_percent=0.2
        )
        return {"recipe_result": result}

    def guardrail_node(self, state: AgentState):
        """Check for chemical issues."""
        query = state['input_query']
        # We pass the full query to the guardrails function
        # The logic needs to be robust enough to extract keywords
        
        # Proposed extraction (simple keyword based for now)
        proposed = []
        lower_q = query.lower()
        if "hdpe" in lower_q: proposed.append("HDPE")
        if "recycled" in lower_q or "scrap" in lower_q or "waste" in lower_q: proposed.append("Recycled")
            
        result = check_chemical_guardrails(query, proposed)
        return {"safety_check": result}

    def respond_node(self, state: AgentState):
        """Generate Dr. Zhang's final response."""
        intent = state['intent']
        recipe = state.get('recipe_result')
        safety = state.get('safety_check', {})
        candidates = state.get('candidates', [])
        
        # Context construction
        context_str = ""
        if intent == "chit_chat":
             context_str = "Context: This is a casual conversation. Be friendly but briefly remind them of your expertise in chemicals."
        elif intent == "inquiry":
            # Just list recent prices
            context_str = "Market Data:\n" + "\n".join(
                [f"- {m.grade_name}: {m.price.value} CNY ({m.price.source})" for m in candidates[:5]]
            )
        elif intent == "optimize":
            if recipe and recipe.get('success'):
                context_str = f"OPTIMAL RECIPE FOUND:\n{json.dumps(recipe['recipe'], indent=2)}\nEst Cost: {recipe['estimated_cost']}"
            else:
                context_str = "Optimization Failed."
        elif intent == "guardrail_check":
            if not safety.get('safe'):
                context_str = f"SAFETY WARNING: {safety['warnings'][0]}"
            else:
                context_str = "Chemical check passed."

        # KNOWLEDGE INJECTION BLOCK
        # This injects specific rules to override LLM hallucinations
        knowledge_base = (
            "\n\n--- CRITICAL DOMAIN KNOWLEDGE ---\n"
            "1. **Substitutions**: Exxon 1018 is C4-LLDPE. The correct substitute is 7042 (LLDPE). NEVER substitute LLDPE with LDPE (like Sinopec LD165) as it weakens the film.\n"
            "2. **Troubleshooting**: 'Blocking' (stickiness) in summer is due to heat/migration. Solution: Add Silica (Opening Agent) or lower winding tension. NEVER recommend mLLDPE for blocking (it is stickier). Slip agents (Erucamide) ARE recommended.\n"
            "3. **Regulatory**: Recycled materials (100% waste/scrap) are STRICTLY PROHIBITED for food liquids (milk, water) by Food Safety Law due to contamination risk and pinholes.\n"
            "-----------------------------------"
        )
        
        system_prompt = (
            "You are Dr. Zhang, a 30-year veteran chemical engineer. "
            "You are COST-SENSITIVE, LACONIC, and DIRECT. "
            f"{knowledge_base}\n"
            "STYLE RULES:\n"
            "1. For 'chit_chat', just be Dr. Zhang. Don't use the 'Cost/Technical Reason' format.\n"
            "2. For all others: Give the answer, the cost, and the technical reason. Be STERN with safety warnings."
        )
        
        user_prompt = f"User Query: {state['input_query']}\n\nTechnical Context:\n{context_str}\n\nDr. Zhang:"
        
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        return {"final_answer": response.content}

# --- Graph Construction ---
def build_agent():
    nodes = DrZhangNodes()
    workflow = StateGraph(AgentState)

    workflow.add_node("analyze", nodes.analyze_node)
    workflow.add_node("retrieve", nodes.retrieve_node)
    workflow.add_node("optimize", nodes.optimize_node)
    workflow.add_node("guardrail", nodes.guardrail_node)
    workflow.add_node("respond", nodes.respond_node)

    workflow.set_entry_point("analyze")

    # Conditional Edges
    def route_intent(state):
        intent = state['intent']
        if intent == "optimize":
            return "retrieve" # Retrieve then optimize
        elif intent == "guardrail_check":
            return "guardrail"
        else:
            return "retrieve" # Default to retrieving info for inquiries

    workflow.add_conditional_edges(
        "analyze",
        route_intent,
        {
            "retrieve": "retrieve",
            "guardrail": "guardrail"
        }
    )

    # Edge Logic
    workflow.add_edge("retrieve", "respond") # Simple inquiry flow
    # Ideally: Retrieve -> Optimize -> Respond
    # But wait, our 'route_intent' sent optimize to 'retrieve'. 
    # We need to chain retrieve -> optimize if intent was optimize.
    
    # Let's fix the graph flow for Optimization:
    # Analyze -> Retrieve -> (if optimize) -> Optimize -> Respond
    #                      -> (if inquiry) -> Respond
    
    def route_retrieval(state):
        if state['intent'] == "optimize":
            return "optimize"
        return "respond"

    # Redefine edges
    workflow.add_conditional_edges(
        "retrieve",
        route_retrieval,
        {
            "optimize": "optimize",
            "respond": "respond"
        }
    )
    
    workflow.add_edge("optimize", "respond")
    workflow.add_edge("guardrail", "respond")
    workflow.add_edge("respond", END)

    return workflow.compile()
