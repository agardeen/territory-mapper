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
                return json.load(f)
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

    def add_rep(self, name, group_id=None):
        rep = {
            "id": str(uuid.uuid4()),
            "name": name,
            "group_id": group_id
        }
        self.data["reps"].append(rep)
        self._save_data()
        return rep

    def update_rep(self, rep_id, name=None, group_id=None):
        for rep in self.data["reps"]:
            if rep["id"] == rep_id:
                if name: rep["name"] = name
                rep["group_id"] = group_id # Allow clearing group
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

    def add_territory(self, name, rep_ids, states=None, zips3=None):
        """
        states: list of STATEFP strings
        zips3: list of ZCTA3 strings
        """
        territory = {
            "id": str(uuid.uuid4()),
            "name": name,
            "rep_ids": rep_ids,
            "composition": {
                "states": states or [],
                "zips3": zips3 or []
            }
        }
        self.data["territories"].append(territory)
        self._save_data()
        return territory
    
    def delete_territory(self, territory_id):
        self.data["territories"] = [t for t in self.data["territories"] if t["id"] != territory_id]
        self._save_data()

    def get_territory_by_id(self, territory_id):
         for t in self.data["territories"]:
             if t["id"] == territory_id:
                 return t
         return None
