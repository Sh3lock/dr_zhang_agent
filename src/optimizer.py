import pulp
from typing import List, Dict, Optional
from src.schema import Material

def calculate_optimal_recipe(
    candidates: List[Material], 
    target_cost: Optional[float] = None,
    min_shrink_percent: float = 0.2
) -> Dict:
    """
    Calculates the cheapest recipe using Linear Programming.
    
    Constraints:
    1. Total Ratio = 1.0
    2. If 'High Shrink' required, sum(ratio of shrink materials) >= min_shrink_percent
    3. Minimize Total Cost
    """
    if not candidates:
        return {"error": "No candidates provided"}

    # 1. Setup Problem
    prob = pulp.LpProblem("Recipe_Optimization", pulp.LpMinimize)

    # 2. Define Variables (0 to 1 for each material)
    # Store ref to material in specific variables
    material_vars = {}
    for mat in candidates:
        # Variable name must be unique and safe
        safe_name = mat.grade_name.replace(" ", "_").replace(".", "")
        material_vars[mat.grade_name] = pulp.LpVariable(safe_name, lowBound=0, upBound=1)

    # 3. Objective Function: Minimize Cost
    prob += pulp.lpSum([
        material_vars[m.grade_name] * m.price.value 
        for m in candidates
    ]), "Total_Cost"

    # 4. Constraints
    
    # C1: Sum of ratios = 1.0 (100%)
    prob += pulp.lpSum([material_vars[m.grade_name] for m in candidates]) == 1.0, "Sum_100"

    # C2: High Shrink Requirement (if requested)
    # We identify which materials have "High Shrink" or "LDPE" (good for shrink)
    shrink_materials = [
        m for m in candidates 
        if "High Shrink" in m.tags or m.category == "LDPE"
    ]
    if shrink_materials:
        prob += pulp.lpSum([
            material_vars[m.grade_name] for m in shrink_materials
        ]) >= min_shrink_percent, "Min_Shrink_Content"

    # 5. Solve
    status = prob.solve(pulp.PULP_CBC_CMD(msg=False))

    # 6. Parse Result
    if pulp.LpStatus[status] != "Optimal":
        return {
            "success": False, 
            "reason": f"Optimization failed: {pulp.LpStatus[status]}"
        }

    recipe = {}
    total_cost = 0.0
    
    for m in candidates:
        ratio = pulp.value(material_vars[m.grade_name])
        if ratio and ratio > 0.001:  # Filter out trivial amounts
            recipe[m.grade_name] = round(ratio * 100, 2)
            total_cost += ratio * m.price.value

    return {
        "success": True,
        "recipe": recipe,
        "estimated_cost": round(total_cost, 2),
        "constraints_met": {
            "min_shrink": f"{min_shrink_percent*100}%"
        }
    }
