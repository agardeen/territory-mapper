import geopandas as gpd
from territory_manager import TerritoryManager

tm = TerritoryManager()

print("Loading Data...")
# We need states to resolve FP to Name
states_gdf = gpd.read_file("states_optimized.geojson")
fp_to_name = dict(zip(states_gdf.STATEFP, states_gdf.NAME))

territories = tm.get_territories()
count = 0

for t in territories:
    current_name = t['name']
    state_fps = t['composition'].get('states', [])
    
    if not state_fps:
        continue
    
    # Resolve names
    state_names = [fp_to_name.get(fp) for fp in state_fps if fp in fp_to_name]
    
    updated_name = current_name
    changed = False
    
    for s_name in state_names:
        if s_name and s_name not in updated_name:
            updated_name += f" {s_name}"
            changed = True
    
    if changed:
        print(f"Renaming: '{current_name}' -> '{updated_name}'")
        # Update in TM (We can use update_territory, but we need to pass all args back)
        tm.update_territory(
            t['id'], 
            updated_name, 
            t['rep_ids'], 
            t['composition']['states'], 
            t['composition']['zips3']
        )
        count += 1
    else:
        print(f"Skipping: '{current_name}' (State name already present or no states assigned)")

print(f"Total Territories Renamed: {count}")
