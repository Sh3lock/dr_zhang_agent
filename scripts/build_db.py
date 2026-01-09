import yaml
import json
import datetime
import sys
from pathlib import Path

# Add src to path to import schema
sys.path.append(str(Path(__file__).parent.parent))

from src.schema import MaterialDatabase, Material

def apply_auto_tags(material: Material):
    """Applies tags based on properties and description."""
    tags = set(material.tags)
    
    # 1. Category Tags
    if material.category == "LLDPE":
        tags.add("General Purpose")
        tags.add("Toughness")
    elif material.category == "LDPE":
        tags.add("High Shrink")
        tags.add("Glossy")
    elif material.category == "HDPE":
        tags.add("Rigid")
        tags.add("Low Shrink")
    elif material.category == "mLLDPE":
        tags.add("High Performance")
        tags.add("Super Tough")
        tags.add("Down-gauging")

    # 2. Description Keyword Tags
    desc = (material.properties.function_description or "").lower()
    if "clarity" in desc or "optics" in desc:
        tags.add("High Clarity")
    if "agricultural" in desc:
        tags.add("Agri-Film")

    # 3. Price Tags (Relative)
    if material.price.value > 9000:
        tags.add("Expensive")
    elif material.price.value < 8500:
        tags.add("Budget")
    
    material.tags = list(tags)
    return material

def main():
    root_dir = Path(__file__).parent.parent
    seed_path = root_dir / "data" / "seed_materials.yaml"
    output_path = root_dir / "data" / "material_database.json"

    print(f"Loading seed data from {seed_path}...")
    
    with open(seed_path, 'r', encoding='utf-8') as f:
        raw_data = yaml.safe_load(f)

    USD_TO_CNY = 7.2  # Fixed exchange rate for demo
    valid_materials_map = {}
    
    for item in raw_data.get('materials', []):
        try:
            # 1. Currency Normalization
            if 'price' in item and item['price'].get('currency') == "USD/ton":
                item['price']['value'] = item['price']['value'] * USD_TO_CNY
                item['price']['currency'] = "CNY"
            
            # 1. Validate via Pydantic
            mat = Material(**item)
            
            # 2. Apply Logic
            mat = apply_auto_tags(mat)
            
            # 3. Deduplicate (Key = Grade Name)
            # If duplicate exists, we can overwrite or skip. 
            # Here we overwrite to keep the latest/most detailed one.
            if mat.grade_name in valid_materials_map:
                print(f"⚠️ Duplicate found: {mat.grade_name} -> Overwriting with new entry.")
            else:
                print(f"✔ Validated: {mat.grade_name}")
            
            valid_materials_map[mat.grade_name] = mat
            
        except Exception as e:
            print(f"❌ Failed to validate {item.get('grade_name', 'Unknown')}: {e}")

    # Convert map back to list
    valid_materials = list(valid_materials_map.values())

    # 4. Create Database Object
    db = MaterialDatabase(
        materials=valid_materials,
        updated_at=datetime.date.today().isoformat(),
        version="1.0"
    )

    # 4. Save
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(db.model_dump_json(indent=2))
    
    print(f"🎉 Database successfully built with {len(valid_materials)} items at {output_path}")

if __name__ == "__main__":
    main()
