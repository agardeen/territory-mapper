from territory_manager import TerritoryManager

tm = TerritoryManager()

# Raw list from image (duplicates intentionally removed in this list definition for cleanliness, 
# but script handles duplicates logic anyway)
groups_to_add = [
    "Provision & Assoc",
    "Rehab Marketing",
    "Drumheller Rehab Sales",
    "Willchair",
    "Target Medical",
    "Heartland",
    "BW Med Sales",
    "LaVenta",
    "Apexequip Medical",
    "CRT Consulting",
    "Health & Rehab",
    "CMD Medical Sales",
    "AMI",
    "Connect Medical Group #45524",
    "Rabson Rehab",
    "Osprey Consulting",
    "Medesco, LLC",
    "Richards Rehab",
    "D & R Rhodes",
    "Mega-Pro Medical Equipment Distributors",
    "FMT & Associates",
    "TheraCare",
    "Jim Stevenson", 
    "Jordan Hannah",
    "Lamar Agencies",
    "Peak Sales & Marketing",
    "Townsend",
    "Medical Marketing",
    "Coombs Consulting",
    "LIFEmed Can Sales Agcy",
    "ProActive Represenative",
    "Capitol Med. Associates",
    "Cyntykol Corp",
    "Patrick Sullivan Sales & Mrk #3876",
    "Paul Miles",
    "Channel Distribution Inc",
    "Strategic AT",
    "Empower Medical Sales",
    "Blessing Specialties"
]

existing_groups = [g['name'] for g in tm.get_groups()]

count = 0
for name in groups_to_add:
    # Basic check - case sensitive for now, but these look consistent
    if name not in existing_groups:
        tm.add_group(name)
        print(f"Added Group: {name}")
        count += 1
    else:
        print(f"Skipped Group: {name} (Already exists)")

print(f"Total Groups Added: {count}")
