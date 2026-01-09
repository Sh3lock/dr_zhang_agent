import os
import yaml
import datetime
import time
from typing import List, Dict, Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load env vars (including TAVILY_API_KEY and OPENAI_API_KEY)
load_dotenv()

from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.messages import SystemMessage, HumanMessage

# --- Configuration ---
DATA_FILE = "data/seed_materials.yaml"

class PriceUpdate(BaseModel):
    latest_price: float = Field(..., description="The numeric price value in CNY/ton")
    currency: str = Field("CNY", description="Currency code")
    date: str = Field(..., description="Date of the price info (YYYY-MM-DD)")
    source: str = Field(..., description="Name of the source website or report")

class MarketDataAgent:
    def __init__(self):
        print("🔧 Initializing Market Data Agent...")
        # Use Qwen-Plus via OpenAI Compatibility (from .env)
        model_name = os.environ.get("MODEL_NAME", "qwen-plus")
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        
        # Initialize Tavily
        if not os.environ.get("TAVILY_API_KEY"):
            raise ValueError("❌ TAVILY_API_KEY is missing via .env")
        
        self.search_tool = TavilySearchResults(
            max_results=3,
            search_depth="advanced", 
            include_domains=[], # Can filter domains if needed
            include_answer=True 
        )
    
    def fetch_price_update(self, grade_name: str, category: str) -> Optional[PriceUpdate]:
        """
        Real-time search and extraction pipeline.
        """
        print(f"\n🔍 Searching for: {grade_name} ({category})...")
        
        # 1. Search Query Design
        # Targeted query for China market prices
        current_year = datetime.date.today().year
        query = f"{grade_name} {category} price China {current_year} current market spot"
        
        try:
            # Execute Search
            results = self.search_tool.invoke({"query": query})
            # Combine snippets for the LLM
            context_text = "\n\n".join([f"Source: {r['url']}\nContent: {r['content']}" for r in results])
        except Exception as e:
            print(f"⚠️ Search failed for {grade_name}: {e}")
            return None

        # 2. Information Extraction with LLM
        parser = JsonOutputParser(pydantic_object=PriceUpdate)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a professional data extraction assistant. Extract the most recent chemical spot price from the provided search snippets. If multiple prices exist, pick the most recent one. If no specific price is found for this EXACT grade, return null."),
            ("user", "Target Grade: {grade_name}\nSearch Results:\n{context}\n\n{format_instructions}")
        ])
        
        chain = prompt | self.llm | parser
        
        try:
            # Invoke LLM
            data = chain.invoke({
                "grade_name": grade_name,
                "context": context_text,
                "format_instructions": parser.get_format_instructions()
            })
            return PriceUpdate(**data)
        except Exception as e:
            # LLM usually errors if it can't find the info and output matches strict schema
            print(f"  > No valid price data extracted.")
            return None

    def run_batch_update(self, limit: int = 5):
        """
        Main loop to verify and update the database.
        limit: Max number of items to update in this demo run (to save API credits/time).
        """
        # 1. Load Data
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            db = yaml.safe_load(f)
        
        materials = db.get('materials', [])
        updates_count = 0
        
        print(f"📂 Loaded {len(materials)} materials. Starting update (Limit: {limit})...")
        
        # 2. Iterate
        for i, mat in enumerate(materials):
            if i >= limit:
                break
                
            grade = mat.get('grade_name')
            cat = mat.get('category')
            
            # Artificial delay to avoid rate limits
            if i > 0: time.sleep(2) 
            
            new_data = self.fetch_price_update(grade, cat)
            
            if new_data:
                # 3. Update Logic
                old_val = mat['price']['value']
                new_val = new_data.latest_price
                
                print(f"  ✅ UPDATE: {grade} | {old_val} -> {new_val} {new_data.currency}")
                print(f"     Src: {new_data.source} ({new_data.date})")
                
                # In-place update
                mat['price']['value'] = new_val
                mat['price']['date'] = new_data.date
                mat['price']['source'] = new_data.source
                mat['price']['currency'] = new_data.currency
                
                # Remove deprecated range fields if specific point data is found
                if 'range_min' in mat['price']: del mat['price']['range_min']
                if 'range_max' in mat['price']: del mat['price']['range_max']
                
                updates_count += 1
            else:
                print(f"  > Skipping {grade} (Data not found/unchanged)")

        # 4. Save Back
        if updates_count > 0:
            print(f"\n💾 Saving {updates_count} updates to {DATA_FILE}...")
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                yaml.dump(db, f, allow_unicode=True, sort_keys=False)
            print("🎉 Database successfully updated!")
        else:
            print("\n🏁 No updates made.")

if __name__ == "__main__":
    agent = MarketDataAgent()
    # Run a small batch to safeguard API credits, but prove the point
    agent.run_batch_update(limit=3) 
