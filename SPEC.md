# Territory Mapper Spec (v2)

## 1. Goal
Build a Python-based web app using Streamlit to map and manage US Sales Territories with high-granularity data.

## 2. Visual Layers (In order of Z-Index/Visibility)
The app must support the following toggleable map layers:
* **Layer 1 (Bottom): US States**
    * Source: US Census State Shapefiles.
    * Style: Thick black borders, no fill.
* **Layer 2: US Counties (FIPS)**
    * Source: US Census County Shapefiles.
    * Style: Grey borders, transparent fill.
* **Layer 3: 3-Digit Zip Codes**
    * Source: Derived from 5-digit ZCTAs (dissolved by first 3 chars).
    * Style: Blue borders, thicker weight.
* **Layer 4 (Top): 5-Digit Zip Codes**
    * Source: US Census ZCTA Shapefiles.
    * Style: Orange borders, thin weight.
    * **PERFORMANCE REQUIREMENT:** Do NOT render all 33,000 zips at once. Either:
        1. Only render 5-digit zips when the user zooms in (dynamic loading).
        2. Or allow the user to filter/select a "Focus State" before rendering the 5-digit layer.

## 3. Core Features
1.  **Sidebar Controls:**
    * "Layer Visibility" checkboxes for States, Counties, 3-Digit, 5-Digit.
    * "State Filter" dropdown (to prevent browser crashes when loading 5-digit zips).
2.  **Data Import:**
    * Upload CSV (Columns: Address, City, State, Zip).
    * **Geocoding:** Check for Lat/Lon columns. If missing, use `geocodio` library to batch geocode.
3.  **Territory Management:**
    * Click a 3-Digit or 5-Digit Zip polygon to "Assign" it to a Territory Group (e.g., "Northwest Region").
    * Color-code polygons based on their assigned Territory.

## 4. Tech Stack
* **Language:** Python 3.11+
* **UI:** Streamlit
* **Mapping:** Folium (st_folium) or PyDeck
* **Data Processing:** Geopandas, Shapely
* **Geocoding:** Geocodio API