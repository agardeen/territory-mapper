import json
import shutil

DATA_FILE = "data.json"
BACKUP_FILE = "data_backup_duplicates.json"

try:
    with open(DATA_FILE, 'r') as f:
        data = json.load(f)
except Exception as e:
    print(f"Error loading data: {e}")
    exit(1)

# Deduplicate Groups
seen_ids = set()
unique_groups = []
for g in data.get("groups", []):
    if g['id'] not in seen_ids:
        unique_groups.append(g)
        seen_ids.add(g['id'])
    else:
        print(f"Removing duplicate group ID: {g['id']} ({g['name']})")

# Deduplicate Reps
seen_r_ids = set()
unique_reps = []
for r in data.get("reps", []):
    if r['id'] not in seen_r_ids:
        unique_reps.append(r)
        seen_r_ids.add(r['id'])
    else:
        print(f"Removing duplicate rep ID: {r['id']} ({r['name']})")

# Deduplicate Territories
seen_t_ids = set()
unique_territories = []
for t in data.get("territories", []):
    if t['id'] not in seen_t_ids:
        unique_territories.append(t)
        seen_t_ids.add(t['id'])
    else:
        print(f"Removing duplicate territory ID: {t['id']} ({t['name']})")

data["groups"] = unique_groups
data["reps"] = unique_reps
data["territories"] = unique_territories

# Backup before Save
shutil.copy(DATA_FILE, BACKUP_FILE)
print(f"Backup created at {BACKUP_FILE}")

with open(DATA_FILE, 'w') as f:
    json.dump(data, f, indent=4)

print("Data deduplication complete.")
