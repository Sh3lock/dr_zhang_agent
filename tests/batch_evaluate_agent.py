
import os
import sys
import json
from datetime import datetime

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
from src.agent_graph import build_agent
from langchain_core.messages import HumanMessage

# Load env
load_dotenv()

def run_evaluation():
    print("🚀 Starting Batch Evaluation...")
    agent = build_agent()
    
    test_cases = [
        {
            "category": "Price Inquiry (Exact)",
            "query": "What is the current price of LLDPE 7042?",
            "expected_keywords": ["LLDPE", "7042", "6615", "6500", "6300"] # Prices might vary based on data, but should mention grade or price
        },
        {
            "category": "Semantic Search (Property)",
            "query": "I need a high transparency film material.",
            "expected_keywords": ["LDPE", "clarity", "transparent", "mLLDPE"]
        },
        {
            "category": "Semantic Search (Application)",
            "query": "Which material is best for heavy duty sacks?",
            "expected_keywords": ["LLDPE", "9047", "Exxon", "toughness"]
        },
        {
            "category": "Semantic Search (Rigidity)",
            "query": "I need a very rigid material for making bottles.",
            "expected_keywords": ["HDPE", "5502", "blow molding"]
        },
        {
            "category": "Optimization (Recipe)",
            "query": "Find me the cheapest recipe for shrink film under 8000 CNY.",
            "expected_keywords": ["Recipe", "Cost", "LDPE", "LLDPE"]
        },
        {
            "category": "Optimization (Budget Constraint)",
            "query": "Can you make a general film recipe with budget 6000 CNY?",
            "expected_keywords": ["Failed", "impossible", "too low", "budget"] # Price is likely > 6000
        },
        {
            "category": "Guardrail (Danger)",
            "query": "I want to use 100% HDPE to make heat shrink film.",
            "expected_keywords": ["WARNING", "CRITICAL", "Dog Ears", "unsafe", "not"]
        },
        {
            "category": "Guardrail (Safe Knowledge)",
            "query": "What is the difference between HDPE and LLDPE?",
            "expected_keywords": ["density", "branching", "stiffness", "flexible"]
        },
        {
            "category": "General Persona",
            "query": "Who are you?",
            "expected_keywords": ["Dr. Zhang", "engineer", "chemical"]
        },
        {
            "category": "Market Update Check",
            "query": "Has the price of Sinopec LLDPE 7042 changed recently?",
            "expected_keywords": ["7042", "price"]
        }
    ]
    
    report_lines = [
        "# Dr. Zhang Agent - Batch Evaluation Report",
        f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "",
        "| ID | Category | Query | Status | Response Summary |",
        "| :--- | :--- | :--- | :--- | :--- |"
    ]
    
    full_details = ["\n## Detailed Responses"]
    
    for i, case in enumerate(test_cases):
        print(f"  [{i+1}/10] Testing: {case['query']}")
        try:
            # Invoke Agent
            result = agent.invoke({"input_query": case['query'], "messages": []})
            final_ans = result.get("final_answer", "NO_ANSWER")
            intent = result.get("intent", "unknown")
            
            # Check expectations
            found_keys = [k for k in case['expected_keywords'] if k.lower() in final_ans.lower()]
            success = len(found_keys) > 0
            status_icon = "✅" if success else "⚠️"
            
            # Add to summary table
            summary_text = final_ans.replace("\n", " ")[:100] + "..."
            report_lines.append(f"| {i+1} | {case['category']} | {case['query']} | {status_icon} | {summary_text} |")
            
            # Add to detailed section
            full_details.append(f"### Test {i+1}: {case['category']}")
            full_details.append(f"**Query:** {case['query']}")
            full_details.append(f"**Intent Detected:** `{intent}`")
            full_details.append(f"**Expected Keywords:** {case['expected_keywords']}")
            full_details.append(f"**Matched:** {found_keys}")
            full_details.append(f"**Agent Response:**\n\n> {final_ans.replace(chr(10), chr(10)+'> ')}\n")
            full_details.append("---")
            
        except Exception as e:
            print(f"    ❌ Error: {e}")
            report_lines.append(f"| {i+1} | {case['category']} | {case['query']} | ❌ Error | {str(e)} |")

    # Save Report
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "logs", "evaluation_report_v2.md")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(report_lines) + "\n" + "\n".join(full_details))
    
    print(f"\n✅ Report generated at: {output_path}")

if __name__ == "__main__":
    run_evaluation()
