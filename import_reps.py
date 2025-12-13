from territory_manager import TerritoryManager

tm = TerritoryManager()

reps_to_add = [
    "Amy Comee",
    "Bari Hurley",
    "Barry Drumheller",
    "Bill Lehr",
    "Bill Mills",
    "Bob Smith",
    "Brad White",
    "Brandon Nickell",
    "Brian Bucher",
    "Carlos Torres",
    "Casey Clark",
    "Chad Duce",
    "Charlie McLamb",
    "Chris Davis",
    "Dave Nesje",
    "David Monceaux",
    "David Morasso",
    "David Rabbiner",
    "Declan McNiece",
    "Denise Burley",
    "Derrick Johnson",
    "Douglas Guzman",
    "Duane Rhodes",
    "Eric Vicino",
    "Frank Agozzino",
    "Glen Wells",
    "Jeff Fishbein",
    "Jeff Hopson",
    "Jim Stevenson",
    "John Burley",
    "John Monroe",
    "John Swandal",
    "Jordan Hannah",
    "Josh Rabbiner",
    "Karen Hopson",
    "Larry Marsolais",
    "Lisa Vons Cooper",
    "Malea Sampsel",
    "Mark Deschamp",
    "Matt Macdonell",
    "Melissa Coombs",
    "Mike Afflerbaugh",
    "Mike Dangerfield",
    "Mike Krym",
    "Mike Lane",
    "Mike Pisano",
    "Mike Quintina",
    "Ming Chang",
    "Nick Kirkpatrick",
    "Patrick Sullivan",
    "Paul Miles",
    "Richard Hopson",
    "Scott Fiss",
    "Scott Hubley",
    "Sean Powers",
    "Steve Brown",
    "Steve Neale",
    "Susan Dittemore",
    "Terry Blessing",
    "Toby Brown",
    "Todd Libey",
    "Todd Owlett",
    "Whittney Ash"
]

existing_reps = [r['name'] for r in tm.get_reps()]

count = 0
for name in reps_to_add:
    if name not in existing_reps:
        tm.add_rep(name)
        print(f"Added {name}")
        count += 1
    else:
        print(f"Skipped {name} (Already exists)")

print(f"Total Reps Added: {count}")
