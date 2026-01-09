import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.optimizer import calculate_optimal_recipe
from src.schema import Material, Price, Properties

def test_optimizer():
    print("🧪 Testing Optimizer Engine (PuLP)...")
    
    # Mock Candidates
    candidates = [
        Material(
            grade_name="Cheap LLDPE", category="LLDPE", tags=["General"],
            price=Price(value=8000, date="2026", source="Mock"),
            properties=Properties(density=0.92, melt_index=2.0)
        ),
        Material(
            grade_name="Expensive LDPE", category="LDPE", tags=["High Shrink"],
            price=Price(value=10000, date="2026", source="Mock"),
            properties=Properties(density=0.92, melt_index=2.0)
        ),
        Material(
            grade_name="Super Expensive mLLDPE", category="mLLDPE", tags=["Tough"],
            price=Price(value=12000, date="2026", source="Mock"),
            properties=Properties(density=0.92, melt_index=2.0)
        )
    ]
    
    # Case: Find cheapest mix with 20% High Shrink
    # Expected: ~80% Cheap LLDPE, ~20% Expensive LDPE. 
    # Cost approx: 0.8*8000 + 0.2*10000 = 6400 + 2000 = 8400.
    
    result = calculate_optimal_recipe(candidates, target_cost=9500, min_shrink_percent=0.2)
    
    if result["success"]:
        print("✅ Optimization Successful!")
        print(f"Recipe: {result['recipe']}")
        print(f"Cost: {result['estimated_cost']}")
        
        # Validation
        if result['recipe'].get('Cheap LLDPE', 0) > 75 and result['recipe'].get('Expensive LDPE', 0) >= 20:
            print("Logic Verified: Favored cheapest valid mix.")
        else:
            print("Logic Warning: Ratios seem unexpected.")
            
    else:
        print(f"❌ Failed: {result['reason']}")

if __name__ == "__main__":
    test_optimizer()
