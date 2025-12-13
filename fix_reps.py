from territory_manager import TerritoryManager
from geopy.geocoders import Nominatim
import time

tm = TerritoryManager()
geolocator = Nominatim(user_agent="territory_mapper_fix_v1")

reps = tm.get_reps()
missing_coords = [r for r in reps if not r.get('coordinates')]

print(f"Found {len(missing_coords)} reps with missing coordinates.")

for r in missing_coords:
    print(f"Fixing {r['name']}...")
    
    # Try strategies
    strategies = []
    
    # 1. Full Address stored
    if r.get('address'):
        strategies.append(r['address'])
        
    # 2. Components
    street = r.get('street', '') or r.get('address', '').split(',')[0] # legacy fallback
    city = r.get('city', '')
    state = r.get('state', '')
    zip_code = r.get('zip_code', '')
    
    if street and city and state:
        strategies.append(f"{street}, {city}, {state}")
        
    # 3. Fallback: City + Zip
    if city and state:
        strategies.append(f"{city}, {state} {zip_code}")
        
    # 4. Fallback: Zip only
    if zip_code:
        strategies.append(f"{zip_code}, USA")

    found_loc = None
    for s in strategies:
        print(f"  Trying: {s}")
        try:
            loc = geolocator.geocode(s)
            if loc:
                print(f"  > Success: {loc.address}")
                found_loc = loc
                break
            time.sleep(1.1)
        except Exception as e:
            print(f"  > Error: {e}")
            
    if found_loc:
        tm.update_rep(r['id'], coordinates=[found_loc.latitude, found_loc.longitude])
        print("  > Updated.")
    else:
        print("  > Could not resolve location.")

print("Done.")
