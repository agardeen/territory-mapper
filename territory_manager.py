import json
import os
import uuid

DATA_FILE = "data.json"

class TerritoryManager:
    def __init__(self):
        self.data = self._load_data()

    def _load_data(self):
        if not os.path.exists(DATA_FILE):
            return {
                "groups": [],
                "reps": [],
                "territories": []
            }
        try:
            with open(DATA_FILE, 'r') as f:
                data = json.load(f)
                
                # MIGRATION: Rename 'zips3' to 'zip_codes' in territories
                migrated = False
                for t in data.get("territories", []):
                    if "composition" in t:
                        if "zips3" in t["composition"]:
                            t["composition"]["zip_codes"] = t["composition"].pop("zips3")
                            migrated = True
                
                if migrated:
                    # Save immediately to persist migration
                    with open(DATA_FILE, 'w') as f_out:
                         json.dump(data, f_out, indent=4)
                         
                return data
        except json.JSONDecodeError:
            return {"groups": [], "reps": [], "territories": []}

    def _save_data(self):
        with open(DATA_FILE, 'w') as f:
            json.dump(self.data, f, indent=4)

    # --- Groups ---
    def get_groups(self):
        return self.data["groups"]

    def add_group(self, name):
        group = {
            "id": str(uuid.uuid4()),
            "name": name
        }
        self.data["groups"].append(group)
        self._save_data()
        return group

    def update_group(self, group_id, name):
        for g in self.data["groups"]:
            if g["id"] == group_id:
                g["name"] = name
                self._save_data()
                return g
        return None

    def delete_group(self, group_id):
        self.data["groups"] = [g for g in self.data["groups"] if g["id"] != group_id]
        # Recursively update reps? Set group_id to None
        for rep in self.data["reps"]:
            if rep.get("group_id") == group_id:
                rep["group_id"] = None
        self._save_data()

    # --- Reps ---
    def get_reps(self):
        return self.data["reps"]

    def add_rep(self, name, group_id=None, street=None, city=None, state=None, zip_code=None, coordinates=None, phone=None, email=None):
        # Construct composite address for geocoding/display
        address_parts = [p for p in [street, city, state, zip_code] if p]
        full_address = ", ".join(address_parts) if address_parts else None

        rep = {
            "id": str(uuid.uuid4()),
            "name": name,
            "group_id": group_id,
            "street": street,
            "city": city,
            "state": state,
            "zip_code": zip_code,
            "address": full_address,
            "coordinates": coordinates, # (lat, lon)
            "phone": phone,
            "email": email
        }
        self.data["reps"].append(rep)
        self._save_data()
        return rep

    def update_rep(self, rep_id, name=None, group_id=None, street=None, city=None, state=None, zip_code=None, coordinates=None, phone=None, email=None):
        for rep in self.data["reps"]:
            if rep["id"] == rep_id:
                if name: rep["name"] = name
                rep["group_id"] = group_id # Allow clearing group
                
                # Update specific fields if provided (allow empty strings to clear)
                if street is not None: rep["street"] = street
                if city is not None: rep["city"] = city
                if state is not None: rep["state"] = state
                if zip_code is not None: rep["zip_code"] = zip_code
                
                if phone is not None: rep["phone"] = phone
                if email is not None: rep["email"] = email
                
                # Reconstruct composite address if any part changed
                # Use existing values if new ones passed as None, but if passed as "" use ""
                s = street if street is not None else rep.get("street", "")
                c = city if city is not None else rep.get("city", "")
                st = state if state is not None else rep.get("state", "")
                z = zip_code if zip_code is not None else rep.get("zip_code", "")
                
                parts = [p for p in [s, c, st, z] if p]
                if parts:
                    rep["address"] = ", ".join(parts)
                
                if coordinates is not None: rep["coordinates"] = coordinates

                self._save_data()
                return rep
        return None

    def delete_rep(self, rep_id):
        self.data["reps"] = [r for r in self.data["reps"] if r["id"] != rep_id]
        # Remove from territories?
        for terr in self.data["territories"]:
            if rep_id in terr.get("rep_ids", []):
                terr["rep_ids"].remove(rep_id)
        self._save_data()

    # --- Territories ---
    def get_territories(self):
        return self.data["territories"]

    def add_territory(self, name, rep_ids, states=None, zip_codes=None):
        """
        states: list of STATEFP strings
        zip_codes: list of Zip strings (3-digit or 5-digit)
        """
        territory = {
            "id": str(uuid.uuid4()),
            "name": name,
            "rep_ids": rep_ids,
            "composition": {
                "states": states or [],
                "zip_codes": zip_codes or []
            }
        }
        self.data["territories"].append(territory)
        self._save_data()
        return territory
    
    def update_territory(self, territory_id, name=None, rep_ids=None, states=None, zip_codes=None):
        for t in self.data["territories"]:
            if t["id"] == territory_id:
                if name: t["name"] = name
                if rep_ids is not None: t["rep_ids"] = rep_ids
                if states is not None: t["composition"]["states"] = states
                if zip_codes is not None: t["composition"]["zip_codes"] = zip_codes
                self._save_data()
                return t
        return None

    def delete_territory(self, territory_id):
        self.data["territories"] = [t for t in self.data["territories"] if t["id"] != territory_id]
        self._save_data()

    def get_territory_by_id(self, territory_id):
         for t in self.data["territories"]:
             if t["id"] == territory_id:
                 return t
         return None
