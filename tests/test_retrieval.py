
import os
import sys
from dotenv import load_dotenv

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.retriever import Retriever

# Load env variables (API Key needed for Embeddings)
load_dotenv()

def test_retrieval(query, expected_keyword=None):
    print(f"\n🔍 Testing Query: '{query}'")
    
    try:
        retriever = Retriever()
        candidates = retriever.find_candidates(query_text=query, top_k=5)
        
        print(f"  Found {len(candidates)} candidates.")
        for i, mat in enumerate(candidates):
            print(f"  {i+1}. {mat.grade_name} ({mat.category}) - Tags: {mat.tags}")
            
        if expected_keyword:
            found = any(expected_keyword.lower() in str(mat).lower() for mat in candidates)
            status = "✅" if found else "❌"
            print(f"  {status} Expectation '{expected_keyword}' found in results.")
            
    except Exception as e:
        print(f"  ❌ Error: {e}")

if __name__ == "__main__":
    print("--- 🚀 Starting Semantic Retrieval Test ---")
    
    # Test 1: Semantic match for property (Transparency -> LDPE)
    test_retrieval("high transparency film", expected_keyword="LDPE")
    
    # Test 2: Semantic match for application (Heavy Duty -> LLDPE/Metallocene)
    test_retrieval("material for heavy duty bags", expected_keyword="Heavy Duty")
    
    # Test 3: Specific Grade lookup by description
    test_retrieval("Sinopec 7042", expected_keyword="7042")
