from territory_manager import TerritoryManager
import json

tm = TerritoryManager()
reps = tm.get_reps()

target = "8795 East Floral Park Dr"
found = [r for r in reps if target.lower() in (r.get('address') or "").lower() or target.lower() in (r.get('street') or "").lower()]

print(f"Found {len(found)} reps for '{target}':")
for r in found:
    print(json.dumps(r, indent=2))
