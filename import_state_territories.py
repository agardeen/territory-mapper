import json
import geopandas as gpd
from territory_manager import TerritoryManager

tm = TerritoryManager()

# Assignments from image
# Format: (State Name, Rep Name)
assignments = [
    ("Alabama", "Denise Burley"),
    ("Alaska", "Duane Rhodes"),
    ("Arizona", "Chris Davis"),
    ("Arkansas", "Brandon Nickell"),
    ("Colorado", "Jim Stevenson"),
    ("Connecticut", "Bari Hurley"),
    ("Delaware", "Nick Kirkpatrick"),
    ("Georgia", "Denise Burley"),
    ("Hawaii", "Declan McNiece"),
    ("Idaho", "Chad Duce"),
    ("Kansas", "Scott Fiss"),
    ("Kentucky", "Bill Mills"),
    ("Louisiana", "Matt Macdonell"),
    ("Maine", "Melissa Coombs"),
    ("Maryland", "John Monroe"),
    ("Michigan", "Casey Clark"),
    ("Minnesota", "Amy Comee"),
    ("Mississippi", "Matt Macdonell"),
    ("Missouri", "Scott Fiss"),
    ("Montana", "Chad Duce"),
    ("North Carolina", "Charlie McLamb"),
    ("North Dakota", "Brian Bucher"),
    ("Nebraska", "Brian Bucher"),
    ("New Hampshire", "Melissa Coombs"),
    ("New Mexico", "Jordan Hannah"),
    ("Oklahoma", "Brandon Nickell"),
    ("Rhode Island", "Bari Hurley"),
    ("South Carolina", "Charlie McLamb"),
    ("South Dakota", "Brian Bucher"),
    ("Tennessee", "John Swandal"),
    ("Utah", "Susan Dittemore"),
    ("Vermont", "Melissa Coombs"),
    ("District of Columbia", "John Monroe"), # Was Washington DC
    ("West Virginia", "Paul Miles"),
    ("Wyoming", "Jim Stevenson")
]

print("Loading Data...")
states_gdf = gpd.read_file("states_optimized.geojson")
zips3_gdf = gpd.read_file("zips3_optimized.geojson")

# Create Map: State Name -> STATEFP
# Normalize output to match our list usually Title Case
name_to_fp = dict(zip(states_gdf.NAME, states_gdf.STATEFP))

# Special case handling if needed
# e.g. "Washington DC" might be "District of Columbia" in the file
name_to_fp["Washington DC"] = name_to_fp.get("District of Columbia")

reps = tm.get_reps()
def get_rep_id(name):
    for r in reps:
        if r['name'] == name:
            return r['id']
    return None

count = 0
for state, rep_name in assignments:
    rep_id = get_rep_id(rep_name)
    if not rep_id:
        print(f"Warning: Rep '{rep_name}' not found. Skipping {state}.")
        continue

    # Get FP
    # Try direct match
    fp = name_to_fp.get(state)
    if not fp:
        # Try adjusting "District of Columbia" etc if not manually handled
        print(f"Warning: State '{state}' not found in logical map. Available keys: {list(name_to_fp.keys())[:5]}...")
        continue

    # Filter Zips by STATEFP (column name in zips3_optimized is usually 'STATEFP' or 'STATEFP10' depending on source)
    # prep_data.py says: zips3['STATEFP'] = zips3['STATEFP']
    
    if 'STATEFP' in zips3_gdf.columns:
        # Use ZCTA3 as this is the 3-digit file
        zip_col = 'ZCTA3' if 'ZCTA3' in zips3_gdf.columns else 'ZCTA5CE10'
        if zip_col not in zips3_gdf.columns:
             print(f"Error: Zip column not found. Cols: {zips3_gdf.columns}")
             break
        state_zips = zips3_gdf[zips3_gdf['STATEFP'] == fp][zip_col].tolist()
    else:
        print(f"Error: STATEFP column missing in Zips3. Cols: {zips3_gdf.columns}")
        break
    
    if not state_zips:
        print(f"Warning: No zip codes found for state '{state}' (FP: {fp}).")
        continue

    # Create Territory
    t_name = f"{state}" 
    
    # Check if exists (by name)
    existing_t = [t for t in tm.get_territories() if t['name'] == t_name]
    if existing_t:
        print(f"Skipping {t_name} (Already exists)")
        continue
    
    tm.add_territory(t_name, rep_id, [], state_zips)
    print(f"Created Territory: {t_name} ({len(state_zips)} zips) -> {rep_name}")
    count += 1

print(f"Total State Territories Created: {count}")
