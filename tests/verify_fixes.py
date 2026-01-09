import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Ensure src can be imported
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.agent_graph import build_agent

def run_test(query, description):
    print(f"\n{'='*20} TEST: {description} {'='*20}")
    print(f"QUERY: {query}\n")
    
    try:
        app = build_agent()
        result = app.invoke({"input_query": query, "messages": []})
        
        intent = result.get("intent")
        answer = result.get("final_answer")
        safety = result.get("safety_check", {})
        
        print(f"DETECTED INTENT: {intent}")
        if safety:
            print(f"SAFETY CHECK: {safety}")
        print("-" * 50)
        print(f"RESPONSE:\n{answer}")
    except Exception as e:
        print(f"ERROR: {e}")
    print(f"{'='*60}\n")
    sys.stdout.flush()

if __name__ == "__main__":
    # Case 1: Identity / Chit-chat
    run_test("Who are you?", "Identity / Chit-chat")

    # Case 2: Substitution (Exxon 1018)
    run_test("ExxonMobil 1018 最近拿不到货，有什么替代品推荐？", "Substitution (Exxon 1018)")

    # Case 3: Troubleshooting (Blocking)
    run_test("夏天膜粘连严重，开口难，怎么办？", "Troubleshooting (Blocking)")

    # Case 4: Regulatory (Recycled for Milk)
    run_test("我想用 100% 回料做牛奶袋来降低成本", "Regulatory (Recycled for Milk)")
