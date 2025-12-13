import pandas as pd
from geopy.geocoders import Nominatim
from territory_manager import TerritoryManager
import time

# Roster Data (Transcribed)
# Columns: REP, STREET ADDRESS, CITY, STATE, ZIP
data = [
    {"name": "Amy Comee", "address": "4828 147Th Ct", "city": "Savage", "state": "MN", "zip": "55378"},
    {"name": "Bari Hurley", "address": "99 West St. Unit L", "city": "Medfield", "state": "MA", "zip": "2052"},
    {"name": "Barry Drumheller", "address": "1830 Piccadilly Circle", "city": "Allentown", "state": "PA", "zip": "18103"},
    {"name": "Bill Lehr", "address": "3 Silverspruce Lane", "city": "Stony Brook", "state": "NY", "zip": "11790"},
    {"name": "Bill Mills", "address": "578 Long Needle Rd", "city": "Brandenburg", "state": "KY", "zip": "40108"},
    {"name": "Bob Smith", "address": "7514 Sedona Cir", "city": "Belleville", "state": "IL", "zip": "62221"},
    {"name": "Brad White", "address": "429 Durian St.", "city": "Vista", "state": "CA", "zip": "92083"},
    {"name": "Brandon Nickell", "address": "2100 E Woodland Circle", "city": "Muskogee", "state": "OK", "zip": "74403"},
    {"name": "Brian Bucher", "address": "27109 Independent Ave Suite 100", "city": "Sioux Falls", "state": "SD", "zip": "57108"},
    {"name": "Carlos Torres", "address": "201 E North St", "city": "Anaheim", "state": "CA", "zip": "92805"},
    {"name": "Casey Clark", "address": "9475 Britonwoods Drive", "city": "Galena", "state": "OH", "zip": "43021"},
    {"name": "Chad Duce", "address": "19221 W Treend Rd", "city": "Post Falls", "state": "ID", "zip": "83854"},
    {"name": "Charlie McLamb", "address": "6727 Castleton Dr", "city": "Clemmons", "state": "NC", "zip": "27012"},
    {"name": "David Monceaux", "address": "8795 East Floral Park Dr", "city": "Floral City", "state": "FL", "zip": "34436"},
    {"name": "David Morasso", "address": "601 Bond Ave NW Unit 603", "city": "Grand Rapids", "state": "MI", "zip": "49503"},
    {"name": "David Rabbiner", "address": "160 Terminal Dr", "city": "Plainview", "state": "NY", "zip": "11803"},
    {"name": "Declan McNiece", "address": "6605 SE Carlton Street", "city": "Portland", "state": "OR", "zip": "97206"},
    {"name": "Denise Burley", "address": "134 Lakeshore Drive", "city": "Monticello", "state": "GA", "zip": "31064"},
    {"name": "Derrick Johnson", "address": "2008 Atherton Drive", "city": "Indian Trail", "state": "NC", "zip": "28079"},
    {"name": "Douglas Guzman", "address": "3532 Studebaker Road", "city": "Long Beach", "state": "CA", "zip": "90808"},
    {"name": "Duane Rhodes", "address": "1901 Seventh Street SE", "city": "Puyallup", "state": "WA", "zip": "98372"},
    {"name": "Eric Vicino", "address": "160 Terminal Dr", "city": "Plainview", "state": "NY", "zip": ""}, # Zip missing in img row, inferred from previous
    {"name": "Frank Agozzino", "address": "4590 Blvd Henri-Bourassa W STE#142", "city": "Saint-Laurent", "state": "QC", "zip": "H4L 0A6"}, # Canada
    {"name": "Glen Wells", "address": "4818 Roadrunner Road", "city": "Paradise Valley", "state": "AZ", "zip": "85253"},
    {"name": "Jeff Fishbein", "address": "253 Maple Leaf Drive", "city": "Toronto", "state": "ON", "zip": "M6L1P2"}, # Canada
    {"name": "Jeff Hopson", "address": "3532 Studebaker Road", "city": "Long Beach", "state": "CA", "zip": "90808"},
    {"name": "Jim Stevenson", "address": "5261 Foxborough Ct", "city": "Littleton", "state": "CO", "zip": "80130"},
    {"name": "John Burley", "address": "134 Lakeshore Drive", "city": "Monticello", "state": "GA", "zip": "31064"},
    {"name": "John Monroe", "address": "7719 Woodvale Dr", "city": "Glen Burnie", "state": "MD", "zip": "21060"},
    {"name": "John Swandal", "address": "3013 Clyde Cir", "city": "Mount Juliet", "state": "TN", "zip": "37122"},
    {"name": "Jordan Hannah", "address": "7123 Dancing Eagle Ave. NE", "city": "Albuquerque", "state": "NM", "zip": "87113"},
    {"name": "Josh Rabbiner", "address": "160 Terminal Dr", "city": "Plainview", "state": "NY", "zip": "11803"},
    {"name": "Karen Hopson", "address": "22780 Waterview Dr", "city": "Canyon Lake", "state": "CA", "zip": "92583"},
    {"name": "Larry Marsolais", "address": "35322 Munroe Ave", "city": "Abbotsford", "state": "BC", "zip": "V3G 1L4"}, # Canada
    {"name": "Lisa Vons Cooper", "address": "3701 Early Dawn Dr", "city": "Sparks", "state": "NV", "zip": "89436"},
    {"name": "Malea Sampsel", "address": "1304 Kaleigh Ct", "city": "Coeur d'Alene", "state": "ID", "zip": "83814"},
    {"name": "Mark Deschamp", "address": "6286 SOUTH URBAN ST", "city": "LITTLETON", "state": "CO", "zip": "80127"},
    {"name": "Matt Macdonell", "address": "7321 Birch St", "city": "New Orleans", "state": "LA", "zip": "70118"},
    {"name": "Melissa Coombs", "address": "25 Buckingham Dr", "city": "Bow", "state": "NH", "zip": "3304"},
    {"name": "Mike Afflerbaugh", "address": "3505 SE 171St Ave", "city": "Vancouver", "state": "WA", "zip": "98683"},
    {"name": "Mike Dangerfield", "address": "302 River Heights Dr", "city": "Cochrane", "state": "AB", "zip": "T4C 0H9"}, # Canada
    {"name": "Mike Krym", "address": "3240 Leeward Circle", "city": "Walworth", "state": "NY", "zip": "14568"},
    {"name": "Mike Lane", "address": "3423 Kings Retreat Court", "city": "Davidsonville", "state": "MD", "zip": "21035"},
    {"name": "Mike Pisano", "address": "8795 East Floral Park Dr", "city": "Floral City", "state": "FL", "zip": "34436"},
    {"name": "Mike Quintina", "address": "99 West St. Unit L", "city": "Medfield", "state": "MA", "zip": "2052"},
    {"name": "Ming Chang", "address": "507 Silver Ridge", "city": "Copley", "state": "OH", "zip": "44321"},
    {"name": "Nick Kirkpatrick", "address": "28 Prince Drive", "city": "Norristown", "state": "PA", "zip": "19403"},
    {"name": "Patrick Sullivan", "address": "113 Cross Bar St", "city": "Georgetown", "state": "TX", "zip": "78633"},
    {"name": "Paul Miles", "address": "435 Mull Ave", "city": "Akron", "state": "OH", "zip": "44313"},
    {"name": "Richard Hopson", "address": "22780 Waterview Dr", "city": "Canyon Lake", "state": "CA", "zip": "92583"},
    {"name": "Scott Fiss", "address": "1401 Haarman Oak Dr", "city": "Chesterfield", "state": "MO", "zip": "63005"},
    {"name": "Scott Hubley", "address": "30 Flandrum Hill Rd", "city": "Cow Bay", "state": "NS", "zip": "B3G1K5"}, # Canada
    {"name": "Sean Powers", "address": "8795 East Floral Park Dr", "city": "Floral City", "state": "FL", "zip": "34436"},
    {"name": "Steve Brown", "address": "2412 JILL CREEK DRIVE", "city": "LITTLE ELM", "state": "TX", "zip": "70568"}, # Zip might be 75068 (typo in list? 70568 is LA. Little Elm is TX 75068)
    {"name": "Steve Neale", "address": "1346 The Alameda Ste 7 Box 99", "city": "San Jose", "state": "CA", "zip": "95126"},
    {"name": "Susan Dittemore", "address": "18300 Stone View Rd", "city": "Monument", "state": "CO", "zip": "80132"},
    {"name": "Terry Blessing", "address": "2018 South Diamond Head Blvd", "city": "Crosby", "state": "TX", "zip": "77532"},
    {"name": "Toby Brown", "address": "5886 DEZAVALA RD. #102-497", "city": "San Antonio", "state": "TX", "zip": "78249"},
    {"name": "Todd Libey", "address": "2195 S West Fox Lane Rd", "city": "Angola", "state": "IN", "zip": "46703"},
    {"name": "Todd Owlett", "address": "9 Tall Acres Drive", "city": "Pittsford", "state": "NY", "zip": "14534"},
    {"name": "Whittney Ash", "address": "220 Lane 585 Lake James", "city": "Fremont", "state": "IN", "zip": "46737"}
]

# Note on Steve Brown: The zip in image is 70568 (Louisiana), but city/state is Little Elm, TX (75068).
# I will use the City/State for geocoding priority.

tm = TerritoryManager()
geolocator = Nominatim(user_agent="territory_mapper_v1")

print(f"Processing {len(data)} Reps...")

stats = {"updated": 0, "not_found": 0, "geocoded": 0, "failed_geo": 0}

existing_reps = tm.get_reps()
rep_map = {r['name'].lower(): r for r in existing_reps}

for item in data:
    name = item['name']
    
    # Construct Address String
    # Nominatim prefers: Street, City, State, Zip, Country
    # Handle Canada if State is 2 chars and looks Canadian? QC, ON, BC, AB, NS
    country = "USA"
    if item['state'] in ["QC", "ON", "BC", "AB", "NS"]:
        country = "Canada"
    
    full_address = f"{item['address']}, {item['city']}, {item['state']} {item['zip']}, {country}"
    
    print(f"Processing: {name}...")
    
    # Geocode
    location = None
    try:
        location = geolocator.geocode(full_address)
        if not location and country == "USA":
             # Try without Zip if failed (sometimes zip mismatch)
             fallback = f"{item['address']}, {item['city']}, {item['state']}, USA"
             print(f"  > Retrying without zip: {fallback}")
             location = geolocator.geocode(fallback)
        
        time.sleep(1.1) # Respect Nominatim 1sec rate limit
    except Exception as e:
        print(f"  > Geocoding Error: {e}")
        stats['failed_geo'] += 1
    
    coords = None
    if location:
        coords = (location.latitude, location.longitude)
        print(f"  > Found: {coords}")
        stats['geocoded'] += 1
    else:
        print(f"  > Location not found for {full_address}")
        stats['failed_geo'] += 1

    # Update Data
    # Find existing rep ID
    target_rep_id = None
    target_group_id = None
    
    existing = rep_map.get(name.lower())
    if existing:
        target_rep_id = existing['id']
        target_group_id = existing['group_id']
        print(f"  > Updating Existing Rep ID: {target_rep_id}")
        tm.update_rep(
            target_rep_id,
            address=full_address,
            coordinates=coords
        )
        stats['updated'] += 1
    else:
        print(f"  > Rep not found in DB: {name}. Creating new...")
        # Since we don't know group, leave None.
        tm.add_rep(name, group_id=None, address=full_address, coordinates=coords)
        stats['updated'] += 1
        stats['not_found'] += 1

print("--- Done ---")
print(stats)
