from territory_manager import TerritoryManager

tm = TerritoryManager()

# Data (Rep, Company) as transcribed from the provided table
roster_data = [
    ("Amy Comee", "Provision & Assoc"),
    ("Bari Hurley", "Rehab Marketing"),
    ("Barry Drumheller", "Drumheller Rehab Sales"),
    ("Bill Lehr", "Willchair"),
    ("Bill Mills", "Target Medical"),
    ("Bob Smith", "Heartland"),
    ("Brad White", "BW Med Sales"),
    ("Brandon Nickell", "LaVenta"),
    ("Brian Bucher", "Provision & Assoc"),
    ("Carlos Torres", "Apexequip Medical"),
    ("Casey Clark", "Target Medical"),
    ("Chad Duce", "CRT Consulting"),
    ("Charlie McLamb", "Health & Rehab"),
    ("Chris Davis", "CMD Medical Sales"),
    ("Dave Nesje", "AMI"),
    ("David Monceaux", "Connect Medical Group #45524"),
    ("David Morasso", "Target Medical"),
    ("David Rabbiner", "Rabson Rehab"),
    ("Declan McNiece", "Osprey Consulting"),
    ("Denise Burley", "Medesco, LLC"),
    ("Derrick Johnson", "Target Medical"),
    ("Douglas Guzman", "Richards Rehab"),
    ("Duane Rhodes", "D & R Rhodes"),
    ("Eric Vicino", "Rabson Rehab"),
    ("Frank Agozzino", "Mega-Pro Medical Equipment Distributors"),
    ("Glen Wells", "FMT & Associates"),
    ("Jeff Fishbein", "TheraCare"),
    ("Jeff Hopson", "Richards Rehab"),
    ("Jim Stevenson", "Jim Stevenson"),
    ("John Burley", "Medesco, LLC"),
    ("John Monroe", "Target Medical"),
    ("John Swandal", "Target Medical"),
    ("Jordan Hannah", "Jordan Hannah"),
    ("Josh Rabbiner", "Rabson Rehab"),
    ("Karen Hopson", "Richards Rehab"),
    ("Larry Marsolais", "Lamar Agencies"),
    ("Lisa Vons Cooper", "AMI"),
    ("Malea Sampsel", "Peak Sales & Marketing"),
    ("Mark Deschamp", "Townsend"),
    ("Matt Macdonell", "Medical Marketing"),
    ("Melissa Coombs", "Coombs Consulting"),
    ("Mike Afflerbaugh", "Peak Sales & Marketing"),
    ("Mike Dangerfield", "LIFEmed Can Sales Agcy"),
    ("Mike Krym", "ProActive Represenative"),
    ("Mike Lane", "Capitol Med. Associates"),
    ("Mike Pisano", "Connect Medical Group #45524"),
    ("Mike Quintina", "Rehab Marketing Replace Richard Dove Jan 1"),
    ("Ming Chang", "Target Medical"),
    ("Nick Kirkpatrick", "Cyntykol Corp"),
    ("Patrick Sullivan", "Patrick Sullivan Sales & Mrk #3876"),
    ("Paul Miles", "Paul Miles"),
    ("Richard Hopson", "Richards Rehab"),
    ("Scott Fiss", "Provision & Assoc"),
    ("Scott Hubley", "Channel Distribution Inc"),
    ("Sean Powers", "Connect Medical Group #45524"),
    ("Steve Brown", "Townsend"),
    ("Steve Neale", "Strategic AT"),
    ("Susan Dittemore", "Empower Medical Sales"),
    ("Terry Blessing", "Blessing Specialties"),
    ("Toby Brown", "Townsend"),
    ("Todd Libey", "Target Medical"),
    ("Todd Owlett", "Rabson Rehab"),
    ("Whittney Ash", "AMI")
]

groups = tm.get_groups()
reps = tm.get_reps()

# Helper to find group ID by name
def get_group_id(name):
    for g in groups:
        if g['name'] == name:
            return g['id']
    # Not found, create
    new_g = tm.add_group(name)
    groups.append(new_g) # Update local cache
    print(f"Created Group: {name}")
    return new_g['id']

# Helper to find rep by name
def get_rep(name):
    for r in reps:
        if r['name'] == name:
            return r
    return None

count_updated = 0
count_created = 0

print("Starting Roster Import...")

for r_name, g_name in roster_data:
    g_id = get_group_id(g_name)
    
    rep = get_rep(r_name)
    if rep:
        # Update existing
        if rep.get('group_id') != g_id:
            tm.update_rep(rep['id'], group_id=g_id)
            # Update local cache
            rep['group_id'] = g_id
            print(f"Updated Rep: {r_name} -> {g_name}")
            count_updated += 1
    else:
        # Create new
        new_r = tm.add_rep(r_name, group_id=g_id)
        reps.append(new_r)
        print(f"Created Rep: {r_name} -> {g_name}")
        count_created += 1

print(f"Import Complete. Updated: {count_updated} Reps, Created: {count_created} Reps.")
