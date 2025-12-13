from geopy.geocoders import Nominatim

geolocator = Nominatim(user_agent="territory_mapper_debug_v1")

addresses = [
    "8795 East Floral Park Dr, Floral City, FL 34436, USA",
    "8795 E Floral Park Dr, Floral City, FL 34436",
    "8795 Floral Park Dr, Floral City, FL 34436",
    "8795 East Floral Park Drive, Floral City, FL 34436",
    "Floral City, FL 34436" # Fallback
]

for addr in addresses:
    print(f"Trying: {addr}")
    try:
        loc = geolocator.geocode(addr)
        if loc:
            print(f"SUCCESS: {loc.address}")
            print(f"Coords: {loc.latitude}, {loc.longitude}")
            break
        else:
            print("FAILED")
    except Exception as e:
        print(f"Error: {e}")
