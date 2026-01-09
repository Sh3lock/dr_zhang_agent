from typing import List, Dict

def check_chemical_guardrails(intent: str, proposed_materials: List[str]) -> Dict:
    """
    Checks for chemical/engineering conflicts.
    
    Rules:
    1. HDPE cannot be the primary material (>50%) for 'Heat Shrink Film' 
       due to high crystallinity (low shrink ratio).
    """
    warnings = []
    
    # Rule 1: HDPE for Shrink Film check
    # Check if 'HDPE' is in the conversation context or proposed materials
    # and if the intent involves "Shrink Film"
    
    is_shrink_film = "shrink" in intent.lower() or "contraction" in intent.lower()
    
    # Simple check: If user explicitly asks for HDPE for shrink
    has_hdpe = any("HDPE" in m.upper() for m in proposed_materials)
    
    if is_shrink_film and has_hdpe:
        # Check if it's the *only* or *major* material?
        # For safety, Dr. Zhang warns against ANY pure HDPE idea for shrink.
        warnings.append(
            "CRITICAL: HDPE (High Density Polyethylene) has high crystallinity and rigidity. "
            "It typically has very poor Transverse Direction (TD) shrinkage. "
            "Using it for Heat Shrink Film will result in 'Dog Ears' and poor package wrapping. "
            "Recommendation: Use LLDPE blended with LDPE."
        )

    # Rule 2: Recycled Material for Food/Liquid
    is_food_liquid = any(term in intent.lower() for term in ["milk", "water", "liquid", "food", "beverage", "dairy"])
    has_recycled = any("RECYCLED" in m.upper() for m in proposed_materials)
    
    if is_food_liquid and has_recycled:
         warnings.append(
            "CRITICAL PROHIBITION: Use of 100% Recycled Material for liquid/food packaging is STRICTLY FORBIDDEN. "
            "Violates Food Safety Law. "
            "Risks: Pinholes (leaking), Contamination (Heavy Metals), and inconsistent heat seal. "
            "Recommendation: Use prime grade LLDPE/LDPE."
         )

    if warnings:
        return {"safe": False, "warnings": warnings}
    
    return {"safe": True, "warnings": []}
