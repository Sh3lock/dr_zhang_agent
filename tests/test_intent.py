
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage
import json

# Load env
load_dotenv()

def test_intent_parsing(query):
    print(f"\n🧪 Testing Query: '{query}'")
    
    system_prompt = (
        "You are a chemical expert assistant. Analyze the user query to determine the Intent."
        "\n\nIntents descriptions:"
        "\n- 'guardrail_check': User PROPOSES a specific chemical application that might be dangerous (e.g., 'I want to use HDPE for shrink film'). Do NOT trigger this for general questions about materials."
        "\n- 'optimize': User asks for a recipe, cost optimization, or finding the cheapest material."
        "\n- 'inquiry': General knowledge questions, market price inquiries, or property lookups."
        "\n\nOutput strictly valid JSON with keys: "
        "\n- 'intent': One of ['inquiry', 'optimize', 'guardrail_check']"
        "\n- 'constraints': A dict strictly containing keys: 'target_price' (number), 'material_type' (str), 'is_shrink_film' (bool)."
    )
    
    llm = ChatOpenAI(model=os.environ.get("MODEL_NAME", "qwen-plus"), temperature=0)
    
    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=query)
    ])
    
    try:
        content = response.content.strip()
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]
        
        analysis = json.loads(content.strip())
        print(f"  ✅ Parsed Result: {json.dumps(analysis, ensure_ascii=False)}")
    except Exception as e:
        print(f"  ❌ Parse Failed: {e}")
        print(f"  Raw Output: {response.content}")

if __name__ == "__main__":
    print("--- 🚀 Starting Intent Analysis Test ---")
    
    # 1. Safe Inquiry (should be inquiry)
    test_intent_parsing("Tell me about HDPE properties.")
    
    # 2. Ambiguous Inquiry (should be inquiry, NOT guardrail)
    test_intent_parsing("What is the difference between HDPE and Shrink Film materials?")
    
    # 3. Dangerous Proposal (should be guardrail_check)
    test_intent_parsing("I want to use 100% HDPE to make shrink film.")
    
    # 4. Optimization (should be optimize)
    test_intent_parsing("Find me a cheap recipe for LLDPE film under 8000 RMB.")
