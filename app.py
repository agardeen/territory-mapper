import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import pandas as pd
from territory_manager import TerritoryManager

st.set_page_config(layout="wide", page_title="Territory Mapper")
tm = TerritoryManager()

@st.cache_data
def load_data():
    states = gpd.read_file("states_optimized.geojson")
    counties = gpd.read_file("counties_optimized.geojson")
    zips3 = gpd.read_file("zips3_optimized.geojson")
    zips5 = gpd.read_file("zips5_optimized.geojson")
    return states, counties, zips3, zips5

def main():
    st.title("Territory Mapper")
    
    # Load Data
    with st.spinner("Loading Map Data..."):
        try:
            states, counties, zips3, zips5 = load_data()
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return

    tab1, tab2 = st.tabs(["Map Explorer", "Territory Management"])

    # --- TAB 1: EXPLORER ---
    with tab1:
        # Sidebar for Map Config
        st.sidebar.header("Map Configuration")
        show_territories = st.sidebar.checkbox("Show Defined Territories", value=False)
        
        # Original Filter Logic
        state_names = sorted(states['NAME'].unique().tolist())
        selected_state_name = st.sidebar.selectbox("Select State for Drill-Down", ["None"] + state_names)

        m = folium.Map(location=[37.09, -95.71], zoom_start=4, control_scale=True)

        # Base Layers
        folium.GeoJson(
            states, name="States",
            style_function=lambda x: {'fillColor': 'transparent', 'color': 'black', 'weight': 2},
            tooltip=folium.GeoJsonTooltip(fields=['NAME'], aliases=['State:'])
        ).add_to(m)

        # Custom Territories Overlay
        if show_territories:
            territories = tm.get_territories()
            reps = tm.get_reps()
            # Create a lookup for Rep Names
            rep_lookup = {r['id']: r['name'] for r in reps}
            
            for t in territories:
                # Merge Geometries
                # This could be slow if complex. Ideally we cache the merged geometry in manager?
                # For now, do it live but keep it simple.
                # Find all States and Zips3 in this territory
                t_states = states[states['STATEFP'].isin(t['composition']['states'])]
                t_zips3 = zips3[zips3['ZCTA3'].isin(t['composition']['zips3'])]
                
                parts = []
                if not t_states.empty: parts.append(t_states)
                if not t_zips3.empty: parts.append(t_zips3)
                
                if parts:
                    merged = gpd.pd.concat(parts, ignore_index=True)
                    # Dissolve to get single boundary
                    # Ensure same CRS before dissolve (should be 4326)
                    territory_geom = merged.dissolve()
                    
                    rep_names = ", ".join([rep_lookup.get(rid, "Unknown") for rid in t['rep_ids']])
                    
                    folium.GeoJson(
                        territory_geom,
                        name=f"Territory: {t['name']}",
                        style_function=lambda x: {
                            'fillColor': 'green', 'color': 'green', 'weight': 2, 'fillOpacity': 0.3
                        },
                        tooltip=f"<b>{t['name']}</b><br>Reps: {rep_names}"
                    ).add_to(m)

        # Drill Down Logic
        if selected_state_name != "None":
            selected_state_row = states[states['NAME'] == selected_state_name].iloc[0]
            selected_state_fp = selected_state_row['STATEFP']
            
            counties_filtered = counties[counties['STATEFP'] == selected_state_fp]
            if 'STATEFP' in zips3.columns:
                zips3_filtered = zips3[zips3['STATEFP'] == selected_state_fp]
            else:
                zips3_filtered = zips3
            zips5_filtered = zips5[zips5['STATEFP'] == selected_state_fp]
            
            # Layers
            if not counties_filtered.empty:
                folium.GeoJson(
                    counties_filtered, name="Counties",
                    style_function=lambda x: {'fillColor': 'transparent', 'color': 'grey', 'weight': 1, 'dashArray': '5, 5'}
                ).add_to(m)

            if not zips3_filtered.empty:
                folium.GeoJson(
                    zips3_filtered, name="3-Digit Zips",
                    style_function=lambda x: {'fillColor': 'transparent', 'color': 'blue', 'weight': 2},
                    tooltip=folium.GeoJsonTooltip(fields=['ZCTA3'], aliases=['Zip3:'])
                ).add_to(m)

            if not zips5_filtered.empty:
                folium.GeoJson(
                    zips5_filtered, name="5-Digit Zips",
                    style_function=lambda x: {'fillColor': 'orange', 'color': 'orange', 'weight': 1, 'fillOpacity': 0.1},
                    tooltip=folium.GeoJsonTooltip(fields=['ZCTA5'], aliases=['Zip5:'])
                ).add_to(m)

            # Zoom
            b = selected_state_row.geometry.bounds
            m.fit_bounds([[b[1], b[0]], [b[3], b[2]]])

        folium.LayerControl().add_to(m)
        st_folium(m, width=1200, height=800)

    # --- TAB 2: MANAGEMENT ---
    with tab2:
        st.header("Territory Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("1. Manage Groups & Reps")
            
            # Groups
            st.markdown("#### Groups")
            new_group = st.text_input("New Group Name")
            if st.button("Add Group"):
                if new_group:
                    tm.add_group(new_group)
                    st.success(f"Added group {new_group}")
                    st.rerun()
            
            groups = tm.get_groups()
            for g in groups:
                st.text(f"- {g['name']}") # Simple list for now

            # Reps
            st.markdown("#### Reps")
            new_rep = st.text_input("New Rep Name")
            rep_group = st.selectbox("Assign Group", ["None"] + [g['name'] for g in groups])
            
            if st.button("Add Rep"):
                if new_rep:
                    gid = next((g['id'] for g in groups if g['name'] == rep_group), None)
                    tm.add_rep(new_rep, gid)
                    st.success(f"Added rep {new_rep}")
                    st.rerun()

            reps = tm.get_reps()
            st.dataframe(pd.DataFrame(reps).drop(columns=['id']) if reps else pd.DataFrame())

        with col2:
            st.subheader("2. Define Territories")
            
            t_name = st.text_input("Territory Name")
            
            # Rep Assignment
            t_reps = st.multiselect("Assign Reps", [r['name'] for r in reps])
            t_rep_ids = [r['id'] for r in reps if r['name'] in t_reps]
            
            # Composition
            # 1. Select States
            t_states = st.multiselect("Select States (Whole)", state_names)
            t_state_fps = [states[states['NAME'] == n].iloc[0]['STATEFP'] for n in t_states]
            
            # 2. Select Zips3 (Filter by State first to manage list size)
            st.markdown("##### Add Partial States (by 3-Digit Zip)")
            filter_state = st.selectbox("Filter Zips by State", ["None"] + state_names, key="zip_filter")
            
            current_zips = st.session_state.get('selected_zips', [])
            
            if filter_state != "None":
                fs_fp = states[states['NAME'] == filter_state].iloc[0]['STATEFP']
                # Filter zips3 by this state
                z3_in_state = zips3[zips3['STATEFP'] == fs_fp]['ZCTA3'].unique().tolist()
                new_zips = st.multiselect(f"Select Zips in {filter_state}", z3_in_state)
                # Append? Complex UI pattern. 
                # Simplification: Just allow selecting zips from the filtered list and ADD them to a pile?
                # Or just basic MultiSelect of ALL zips (too large).
                # Let's start simple: User selects States to include WHOLE, and Zips3.
                pass 
            
            # To handle zips3 selection efficiently across multiple states, we might need a better UI component.
            # Simplified approach: Just text input for Zips3 (comma separated) for power users, 
            # OR just Select Box that adds to a list stored in session state.
            
            st.markdown("Selected Zips3:")
            zip_input = st.text_area("Enter 3-Digit Zips (comma separated)", help="e.g. 550, 551, 553")
            
            if st.button("Create Territory"):
                if t_name:
                    zips_list = [z.strip() for z in zip_input.split(',')] if zip_input else []
                    tm.add_territory(t_name, t_rep_ids, t_state_fps, zips_list)
                    st.success(f"Created Territory: {t_name}")
                    st.rerun()
            
            st.divider()
            st.subheader("Existing Territories")
            territories = tm.get_territories()
            for t in territories:
                st.write(f"**{t['name']}**")
                if st.button(f"Delete {t['name']}", key=t['id']):
                    tm.delete_territory(t['id'])
                    st.rerun()

if __name__ == "__main__":
    main()
