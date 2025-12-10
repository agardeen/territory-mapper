import requests
import geopandas as gpd
import os
from pathlib import Path

def download_file(url, local_filename):
    """Downloads a file from a URL to a local filename."""
    if os.path.exists(local_filename):
        print(f"File {local_filename} already exists. Skipping download.")
        return

    print(f"Downloading {url} to {local_filename}...")
    try:
        with requests.get(url, stream=True) as r:
            r.raise_for_status()
            with open(local_filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print("Download complete.")
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        # Cleanup partial file
        if os.path.exists(local_filename):
            os.remove(local_filename)
        raise

def process_data():
    # 1. URLs and Paths
    zcta_url = "https://www2.census.gov/geo/tiger/TIGER2024/ZCTA520/tl_2024_us_zcta520.zip"
    zcta_zip_path = "tl_2024_us_zcta520.zip"
    
    county_url = "https://www2.census.gov/geo/tiger/TIGER2024/COUNTY/tl_2024_us_county.zip"
    county_zip_path = "tl_2024_us_county.zip"
    
    state_url = "https://www2.census.gov/geo/tiger/TIGER2024/STATE/tl_2024_us_state.zip"
    state_zip_path = "tl_2024_us_state.zip"

    # 2. Downloads
    download_file(zcta_url, zcta_zip_path)
    download_file(county_url, county_zip_path)
    download_file(state_url, state_zip_path)

    # 3. Process States
    print("Loading State shapefile...")
    states_gdf = gpd.read_file(f"zip://{state_zip_path}")
    
    # Save optimized states
    print("Optimizing States (CRS: 4326, Simplify: 0.01)...")
    states_out = states_gdf[['STATEFP', 'NAME', 'STUSPS', 'geometry']].to_crs(epsg=4326)
    states_out['geometry'] = states_out.simplify(tolerance=0.01)
    states_out.to_file("states_optimized.geojson", driver='GeoJSON')

    # 4. Process Counties
    print("Loading County shapefile...")
    counties_gdf = gpd.read_file(f"zip://{county_zip_path}")
    
    print("Optimizing Counties (CRS: 4326, Simplify: 0.01)...")
    counties_out = counties_gdf.to_crs(epsg=4326)
    counties_out['geometry'] = counties_out.simplify(tolerance=0.01)
    counties_out.to_file("counties_optimized.geojson", driver='GeoJSON')

    # 5. Process ZCTAs
    print("Loading ZCTA shapefile...")
    zcta_gdf = gpd.read_file(f"zip://{zcta_zip_path}")
    
    # Identify ZCTA column
    if 'ZCTA5CE20' not in zcta_gdf.columns:
        possible_cols = [c for c in zcta_gdf.columns if 'ZCTA' in c]
        zcta_col = possible_cols[0] if possible_cols else 'ZCTA5CE20'
    else:
        zcta_col = 'ZCTA5CE20'

    # Create 3-digit ZCTA
    zcta_gdf['ZCTA3'] = zcta_gdf[zcta_col].astype(str).str.slice(0, 3)

    print("Dissolving to 3-digit ZCTAs...")
    zips3 = zcta_gdf.dissolve(by='ZCTA3')
    zips3 = zips3.reset_index()
    
    print("Optimizing Zips3 (CRS: 4326, Simplify: 0.01) + Adding StateFP...")
    zips3 = zips3.to_crs(epsg=4326)
    zips3['geometry'] = zips3.simplify(tolerance=0.01)

    # Spatial Join Zips3 to States for filtering
    # Need to match Zips3 to a state. Use centroid.
    zips3_centroids = zips3.copy()
    zips3_centroids['centroid'] = zips3_centroids.centroid
    zips3_centroids = zips3_centroids.set_geometry('centroid')

    # Use raw states (states_gdf) or optimized states?
    # Using optimized states (states_out) since we have them in memory in correct CRS (4326)?
    # Wait, states_out is local in previous scope if I didn't return it. 
    # Let's re-use states_out logic or just use states_gdf (need check CRS).
    # Easier: use states_gdf (raw) and ensure CRS match.
    # zips3 is 4326 now. states_gdf is NAD83 (4269).
    # Let's Reproject zips3_centroids to 4269 for join to match states_gdf for accuracy?
    # Or optimize states to 4326.
    
    # Let's perform join using the states_out (which is 4326 and simplified) or standard join?
    # Safe bet: Filter requires STATEFP.
    # Let's use the `states_out` if available.
    # Revisiting code structure... states_out was created earlier.
    
    # Re-reading states for join to be safe and clear
    states_for_join = states_gdf[['STATEFP', 'geometry']].to_crs(epsg=4326)
    
    joined_z3 = gpd.sjoin(zips3_centroids, states_for_join, how='left', predicate='within')
    zips3['STATEFP'] = joined_z3['STATEFP']
    
    zips3.to_file("zips3_optimized.geojson", driver='GeoJSON')

    print("Creating zips5_optimized.geojson with State Mapping...")
    # Spatial Join ZCTAs with States to get STATEFP
    # Optimize ZCTA GDF for join (Keep native CRS for join with raw states)
    zcta_minimal = zcta_gdf[[zcta_col, 'geometry']].copy()
    zcta_minimal.rename(columns={zcta_col: 'ZCTA5'}, inplace=True)
    
    # Use raw states for join to ensure accuracy (simplification can create gaps)
    states_minimal = states_gdf[['STATEFP', 'NAME', 'geometry']]
    
    print("Performing Spatial Join (ZCTAs + States)...")
    # Use centroids for speed/cleanliness
    zcta_minimal['centroid'] = zcta_minimal.centroid
    zcta_centroids = zcta_minimal.set_geometry('centroid')
    
    # Join
    joined = gpd.sjoin(zcta_centroids, states_minimal, how='left', predicate='within')
    
    joined_data = joined[['STATEFP', 'NAME']] 
    
    # Merge back to polygons
    zcta_final = zcta_minimal.drop(columns=['centroid']).join(joined_data)
    
    # Optimize Zips5
    # Just CRS 4326, no simplification requested for filtering (keep detail or simplify lightly?)
    # User said: "Update prep_data.py: Move the to_crs(epsg=4326) and .simplify(tolerance=0.01) logic here"
    # User previously only asked to simplify States/Counties/Zips3.
    # We will ONLY do CRS 4326 for Zips5 to keep it compatible but fully detailed as requested implicitly.
    print("Optimizing Zips5 (CRS: 4326)...")
    zcta_final = zcta_final.to_crs(epsg=4326)
    
    print("Saving zips5_optimized.geojson...")
    zcta_final.to_file("zips5_optimized.geojson", driver='GeoJSON')
    
    print("Processing complete.")

def main():
    try:
        process_data()
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    main()

