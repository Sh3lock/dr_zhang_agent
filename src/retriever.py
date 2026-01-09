import json
import os
from pathlib import Path
from typing import List, Optional
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document
from src.schema import MaterialDatabase, Material

class Retriever:
    def __init__(self):
        self.db_path = Path(__file__).parent.parent / "data" / "material_database.json"
        self.db = self._load_db()
        self.vector_store = self._build_vector_store()

    def _load_db(self) -> MaterialDatabase:
        if not self.db_path.exists():
            raise FileNotFoundError(f"Database not found at {self.db_path}. Run build_db.py first.")
        with open(self.db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return MaterialDatabase(**data)

    def _build_vector_store(self):
        """Builds an in-memory FAISS index from material descriptions."""
        # Use DashScope compatible embedding model
        # Note: Depending on the specific subscription, 'text-embedding-v1' or 'text-embedding-v2' 
        # is usually available. We default to V1 which is standard.
        embeddings = OpenAIEmbeddings(
            model="text-embedding-v1",
            check_embedding_ctx_length=False,
            chunk_size=5  # DashScope limit is often small (e.g. 8)
        )
        
        docs = []
        for mat in self.db.materials:
            # Create a rich semantic representation
            # We include tags, category, and properties to capture "hard" or "stiff" or "shrink" meanings
            text_repr = (
                f"Grade: {mat.grade_name}. "
                f"Category: {mat.category}. "
                f"Price: {mat.price.value} {mat.price.currency}. "
                f"Tags: {', '.join(mat.tags)}. "
                f"Description: {mat.properties.function_description if mat.properties.function_description else ''}. "
                f"Notes: {mat.notes if mat.notes else ''}. "
                f"Properties: {mat.properties}"
            )
            # Store the grade_name in metadata to retrieve the full object later
            docs.append(Document(page_content=text_repr, metadata={"grade_name": mat.grade_name}))
            
        return FAISS.from_documents(docs, embeddings)

    def find_candidates(
        self, 
        query_text: str = "",
        categories: Optional[List[str]] = None, 
        max_price: Optional[float] = None,
        top_k: int = 10
    ) -> List[Material]:
        """
        Hybrid Search: Vector Similarity (if query provided) + Hard Filters.
        """
        # 1. Semantic Search (or get all if no query)
        if query_text:
            # Retrieve top_k * 2 to allow for post-filtering attrition
            docs_and_scores = self.vector_store.similarity_search_with_score(query_text, k=top_k * 2)
            # Extract grade names. Note: FAISS score is L2 distance (lower is better) or different depending on impl.
            # similarity_search returns results sorted by relevance.
            found_grades = {doc.metadata["grade_name"] for doc, _ in docs_and_scores}
            
            # Map back to Material objects, keeping order implies we need a list
            # But for simple filtering, set intersection is easier.
            # Let's keep the order from semantic search!
            candidates = []
            seen_grades = set()
            for doc, _ in docs_and_scores:
                g_name = doc.metadata["grade_name"]
                mat = self.get_material_by_name(g_name) # Exact lookup
                if mat and g_name not in seen_grades:
                    candidates.append(mat)
                    seen_grades.add(g_name)
        else:
            candidates = self.db.materials

        # 2. Apply Hard Filters (Categories & Price)
        filtered_results = []
        for mat in candidates:
            cat_match = not categories or mat.category in categories
            price_match = not max_price or mat.price.value <= max_price
            
            if cat_match and price_match:
                filtered_results.append(mat)
        
        # Limit to top_k after filtering
        return filtered_results[:top_k]

    def get_material_by_name(self, name: str) -> Optional[Material]:
        """Exact or Fuzzy find a material by name logic."""
        # Optimized for the lookup above using exact match first
        for mat in self.db.materials:
            if mat.grade_name == name:
                return mat
        # Fallback to fuzzy
        name_lower = name.lower()
        for mat in self.db.materials:
            if name_lower in mat.grade_name.lower():
                return mat
        return None
