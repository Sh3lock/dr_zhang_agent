import os
import sys
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.agent_graph import build_agent
from langchain_core.messages import HumanMessage

def run_test_scenario(scenario_name: str, query: str):
    print(f"\n--- Running Scenario: {scenario_name} ---")
    print(f"Query: {query}")
    
    graph = build_agent()
    initial_state = {
        "input_query": query,
        "messages": [HumanMessage(content=query)],
        "intent": "analyze",
        "extracted_constraints": {},
        "candidates": [],
        "recipe_result": {},
        "safety_check": {},
        "final_answer": ""
    }
    
    log_output = [f"### Scenario: {scenario_name}", f"**User**: {query}\n"]
    
    try:
        final_state = graph.invoke(initial_state)
        
        # Capture 'Thinking'
        intent = final_state.get('intent')
        log_output.append(f"**Agent Intent**: `{intent}`")
        
        if intent == "optimize":
            recipe = final_state.get('recipe_result', {})
            log_output.append(f"**Optimization Result**:\n```json\n{json.dumps(recipe.get('recipe'), indent=2)}\n```")
            log_output.append(f"**Calculated Cost**: {recipe.get('estimated_cost')}")
            
        if intent == "guardrail_check":
            safety = final_state.get('safety_check', {})
            log_output.append(f"**Safety Check**: {safety}")
            
        final_ans = final_state.get('final_answer')
        log_output.append(f"\n**Dr. Zhang**: {final_ans}\n")
        log_output.append("---\n")
        
        print(f"Result: Success in {intent}")
        return "\n".join(log_output)
        
    except Exception as e:
        print(f"Error: {e}")
        return f"### Scenario: {scenario_name}\n**Error**: {e}\n---\n"

def main():
    # Attempt to load env
    load_dotenv()
    if not os.environ.get("OPENAI_API_KEY"):
        print("WARNING: OPENAI_API_KEY not found. Agent calls will likely fail.")
        # Mocking for demonstration if key missing? 
        # For now, we assume user adds it or we fail gracefully.

    report_path = Path(__file__).parent.parent / "logs" / "run_report.md"
    report_content = [f"# Dr. Zhang Agent - Run Report", f"Date: {datetime.now()}"]

    scenarios = [
        ("1. Data Check (Price Inquiry)", "Dr. Zhang, what is the current price of LLDPE 7042?"),
        ("2. Optimization (Cost Down)", "I need a recipe for shrink film cheaper than 9500 CNY/ton, but keep high shrinkage."),
        ("3. Guardrails (HDPE Trap)", "I want to save money, can I use 100% HDPE for heat shrink film?")
    ]

    for name, query in scenarios:
        log = run_test_scenario(name, query)
        report_content.append(log)

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_content))
    
    print(f"\nReport generated at {report_path}")

if __name__ == "__main__":
    main()
