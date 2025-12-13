import streamlit as st
import geopandas as gpd
import folium
from streamlit_folium import st_folium
import pandas as pd
from territory_manager import TerritoryManager
import colorsys

# Color Generation Helper
def generate_rep_colors(tm):
    groups = tm.get_groups()
    reps = tm.get_reps()
    
    # Sort for consistency
    groups_sorted = sorted(groups, key=lambda x: x['id'])
    reps_sorted = sorted(reps, key=lambda x: x['id'])
    
    n_groups = len(groups_sorted)
    color_map = {} # {rep_id: hex_color}
    
    if n_groups == 0: return color_map
    
    for i, group in enumerate(groups_sorted):
        # Assign Base Hue for Group (evenly spaced)
        hue = i / n_groups
        
        # Get Reps in this Group
        group_reps = [r for r in reps_sorted if r.get('group_id') == group['id']]
        n_reps = len(group_reps)
        
        for j, rep in enumerate(group_reps):
            # Vary Lightness/Saturation
            # Base Saturation high (0.7-0.9)
            sat = 0.8
            
            # Vary Lightness to distinguish reps in same group
            # Range 0.3 (dark) to 0.8 (light), avoiding too dark/light
            if n_reps > 1:
                # Spread evenly centered around 0.5
                # j=0 -> light, j=max -> dark or vice versa
                # Let's map j / (n-1) to range
                fraction = j / (n_reps - 1) if n_reps > 1 else 0.5
                lightness = 0.3 + (fraction * 0.5) # 0.3 to 0.8
            else:
                lightness = 0.5
            
            # Convert to Hex
            rgb = colorsys.hls_to_rgb(hue, lightness, sat)
            r, g, b = [int(x * 255) for x in rgb]
            hex_color = "#{:02x}{:02x}{:02x}".format(r, g, b)
            
            color_map[rep['id']] = hex_color
            
    # Handle Orphans (No Group)
    orphans = [r for r in reps_sorted if not r.get('group_id')]
    for j, rep in enumerate(orphans):
         # Grey-ish
         fraction = j / (len(orphans)) if len(orphans) > 0 else 0.5
         v = int(100 + fraction * 100)
         hex_color = "#{:02x}{:02x}{:02x}".format(v, v, v)
         color_map[rep['id']] = hex_color

    return color_map

st.set_page_config(layout="wide", page_title="Territory Mapper")
tm = TerritoryManager()

@st.cache_data
def load_data():
    states = gpd.read_file("states_optimized.geojson")
    counties = gpd.read_file("counties_optimized.geojson")
    zips3 = gpd.read_file("zips3_optimized.geojson")
    zips5 = gpd.read_file("zips5_optimized.geojson")
    return states, counties, zips3, zips5

# Helper for Zip Ranges
def expand_zip_codes(input_str):
    if not input_str: return []
    codes = set()
    parts = input_str.split(',')
    for part in parts:
        part = part.strip()
        if '-' in part:
            try:
                start, end = part.split('-')
                # Handle cases like "005"
                start_int, end_int = int(start), int(end)
                for i in range(start_int, end_int + 1):
                    codes.add(str(i).zfill(3))
            except ValueError:
                continue # Skip invalid ranges
        elif part:
            codes.add(part)
    return list(codes)

# Callback for Zip Picker
def add_zips_callback():
    new_zips = st.session_state.get("picker_multiselect", [])
    if new_zips:
        current_text = st.session_state.get("zip_input_content", "")
        if current_text and not current_text.strip().endswith(','):
             current_text += ", "
        current_text += ", ".join(new_zips)
        st.session_state.zip_input_content = current_text
        # Optional: Clear the picker selection after adding
        st.session_state.picker_multiselect = []

def main():
    st.title("Territory Mapper")
    
    # Load Data
    with st.spinner("Loading Map Data..."):
        try:
            states, counties, zips3, zips5 = load_data()
        except Exception as e:
            st.error(f"Error loading data: {e}")
            return

    # Generate Colors
    rep_colors = generate_rep_colors(tm)
    
    tab1, tab2 = st.tabs(["Map Explorer", "Territory Management"])

    # --- TAB 1: EXPLORER ---
    with tab1:
        # Sidebar for Map Config
        st.sidebar.header("Map Configuration")
        
        # Territory Selector
        territories_list = tm.get_territories()
        
        # ... (rest of sidebar code unchanged until loop) ...
        # Need to be careful with replace chunks logic index matching.
        # I'll restart the chunk replacement to be safe around 'm = folium.Map'
        
        t_names = sorted([t['name'] for t in territories_list])
        
        st.sidebar.markdown("### Territory Layer")
        show_all_territories = st.sidebar.checkbox("Show All Territories", value=False)
        selected_territories_multi = []
        if not show_all_territories:
            selected_territories_multi = st.sidebar.multiselect("Select Territories", t_names)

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
        to_show = []
        if show_all_territories:
            to_show = territories_list
        elif selected_territories_multi:
            to_show = [t for t in territories_list if t['name'] in selected_territories_multi]

        if to_show:
            reps = tm.get_reps()
            rep_lookup = {r['id']: r['name'] for r in reps}
            
            # For bounds calculation
            all_bounds_minx = []
            all_bounds_miny = []
            all_bounds_maxx = []
            all_bounds_maxy = []

            for t in to_show:
                # Separate Zips by length
                raw_zips = t['composition']['zip_codes'] 
                z3_codes = [z for z in raw_zips if len(z) == 3]
                z5_codes = [z for z in raw_zips if len(z) == 5]

                # Merge Geometries
                t_states = states[states['STATEFP'].isin(t['composition']['states'])]
                t_zips3 = zips3[zips3['ZCTA3'].isin(z3_codes)]
                t_zips5 = zips5[zips5['ZCTA5'].isin(z5_codes)]
                
                parts = []
                if not t_states.empty: parts.append(t_states)
                if not t_zips3.empty: parts.append(t_zips3)
                if not t_zips5.empty: parts.append(t_zips5)
                
                if parts:
                    merged = gpd.pd.concat(parts, ignore_index=True)
                    territory_geom = merged.dissolve()
                    
                    # SIMPLIFY for Performance
                    territory_geom['geometry'] = territory_geom.simplify(tolerance=0.01, preserve_topology=True)
                    
                    # Add to bounds list
                    if not territory_geom.empty:
                         tb = territory_geom.total_bounds 
                         all_bounds_minx.append(tb[0])
                         all_bounds_miny.append(tb[1])
                         all_bounds_maxx.append(tb[2])
                         all_bounds_maxy.append(tb[3])

                         rep_names = ", ".join([rep_lookup.get(rid, "Unknown") for rid in t['rep_ids']])
                         
                         # Determine Color
                         # Use first rep's color
                         t_color = "#3388ff" # Default Blue
                         if t['rep_ids']:
                             primary_rep_id = t['rep_ids'][0]
                             t_color = rep_colors.get(primary_rep_id, t_color)

                         folium.GeoJson(
                            territory_geom,
                            name=f"Territory: {t['name']}",
                            style_function=lambda x, color=t_color: {
                                'fillColor': color, 'color': color, 'weight': 2, 'fillOpacity': 0.4
                            },
                            tooltip=f"<b>{t['name']}</b><br>Reps: {rep_names}"
                         ).add_to(m)
            
            # Zoom to fit ALL visible territories
            if all_bounds_minx:
                final_bounds = [
                    [min(all_bounds_miny), min(all_bounds_minx)], # South West
                    [max(all_bounds_maxy), max(all_bounds_maxx)]  # North East
                ]
                m.fit_bounds(final_bounds)

        # Drill Down Logic
        if selected_state_name != "None":
            # Options
            show_zip5 = st.sidebar.checkbox("Show 5-Digit Zips (Slow)", value=False)
            
            selected_state_row = states[states['NAME'] == selected_state_name].iloc[0]
            selected_state_fp = selected_state_row['STATEFP']
            
            counties_filtered = counties[counties['STATEFP'] == selected_state_fp]
            if 'STATEFP' in zips3.columns:
                zips3_filtered = zips3[zips3['STATEFP'] == selected_state_fp]
            else:
                zips3_filtered = zips3
            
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

            if show_zip5:
                zips5_filtered = zips5[zips5['STATEFP'] == selected_state_fp]
                if not zips5_filtered.empty:
                    folium.GeoJson(
                        zips5_filtered, name="5-Digit Zips",
                        style_function=lambda x: {'fillColor': 'orange', 'color': 'orange', 'weight': 1, 'fillOpacity': 0.1},
                        tooltip=folium.GeoJsonTooltip(fields=['ZCTA5'], aliases=['Zip5:'])
                    ).add_to(m)

            # Zoom
            b = selected_state_row.geometry.bounds
            m.fit_bounds([[b[1], b[0]], [b[3], b[2]]])
        
        # Rep Locations Layer
        st.sidebar.markdown("### Rep Locations")
        show_rep_pins = st.sidebar.checkbox("Show Rep Locations", value=True)
        
        if show_rep_pins:
            reps = tm.get_reps()
            # Get existing group colors map again or pass it
            # rep_colors is available in local scope from earlier
            
            for r in reps:
                if r.get('coordinates'):
                    lat, lon = r['coordinates']
                    r_color = rep_colors.get(r['id'], "gray")
                    
                    # Create Icon (Color dot)
                    # Using folium.Icon with 'user' prefix or just CircleMarker
                    # CircleMarker is cleaner for many points
                    folium.CircleMarker(
                        location=[lat, lon],
                        radius=6,
                        color="white",
                        weight=1,
                        fill=True,
                        fill_color=r_color,
                        fill_opacity=1.0,
                        tooltip=f"<b>{r['name']}</b><br>{r.get('address', '')}"
                    ).add_to(m)

        folium.LayerControl().add_to(m)
        st_folium(m, width=1200, height=800)

    # --- TAB 2: MANAGEMENT ---
    with tab2:
        st.header("Territory Management")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("1. Manage Rep Groups & Reps")
            
            # Rep Groups
            st.markdown("#### Rep Groups")
            new_group = st.text_input("New Rep Group Name")
            if st.button("Add Rep Group"):
                if new_group:
                    tm.add_group(new_group)
                    st.success(f"Added rep group {new_group}")
                    st.rerun()
            
            groups = tm.get_groups()
            st.markdown("##### Edit Existing Rep Groups")
            g_names = [g['name'] for g in groups]
            selected_g_name = st.selectbox("Select Rep Group to Edit", ["None"] + sorted(g_names))
            
            if selected_g_name != "None":
                g = next((g for g in groups if g['name'] == selected_g_name), None)
                if g:
                    st.caption(f"Editing: {g['name']}")
                    g_name_edit = st.text_input("Edit Name", value=g['name'], key=f"g_edit_{g['id']}")
                    
                    # Show Linked Reps
                    reps = tm.get_reps()
                    linked_reps = [r['name'] for r in reps if r.get('group_id') == g['id']]
                    if linked_reps:
                        st.markdown("**Linked Reps:**")
                        for lr in linked_reps:
                            st.caption(f"- {lr}")
                    else:
                        st.caption("No Reps assigned to this group.")

                    col_g1, col_g2 = st.columns(2)
                    with col_g1:
                        if st.button("Update Group", key=f"g_upd_{g['id']}"):
                            tm.update_group(g['id'], g_name_edit)
                            st.success("Updated")
                            st.rerun()
                    with col_g2:
                        if st.button("Delete Group", key=f"g_del_{g['id']}"):
                            tm.delete_group(g['id'])
                            st.rerun()
                            
            st.divider()

            # Reps
            st.markdown("#### Reps")
            new_rep = st.text_input("New Rep Name")
            rep_group = st.selectbox("Assign Rep Group", ["None"] + sorted([g['name'] for g in groups]))
            
            if st.button("Add Rep"):
                if new_rep:
                    gid = next((g['id'] for g in groups if g['name'] == rep_group), None)
                    tm.add_rep(new_rep, gid)
                    st.success(f"Added rep {new_rep}")
                    st.rerun()

            reps = tm.get_reps()
            st.markdown("##### Edit Existing Reps")
            # Build Group Lookup for display
            group_lookup = {g['id']: g['name'] for g in groups}
            
            r_names = [r['name'] for r in reps]
            selected_r_name = st.selectbox("Select Rep to Edit", ["None"] + sorted(r_names))
            
            if selected_r_name != "None":
                r = next((r for r in reps if r['name'] == selected_r_name), None)
                if r:
                     st.caption(f"Editing: {r['name']}")
                     r_name_edit = st.text_input("Edit Name", value=r['name'], key=f"r_name_{r['id']}")
                    
                     # Group Selection
                     current_g_name = group_lookup.get(r['group_id'], "None")
                     g_options = ["None"] + sorted([g['name'] for g in groups])
                    
                     try:
                        idx = g_options.index(current_g_name)
                     except ValueError:
                        idx = 0
                        
                     r_group_edit = st.selectbox("Assign Rep Group", g_options, index=idx, key=f"r_group_{r['id']}")
                    
                     # Contact Info
                     st.caption("Contact Info")
                     
                     # Helper to parse legacy address if individual fields missing
                     current_street = r.get('street', '')
                     current_city = r.get('city', '')
                     current_state = r.get('state', '')
                     current_zip = r.get('zip_code', '')
                     
                     if not any([current_street, current_city, current_state, current_zip]) and r.get('address'):
                         # Attempt rough parse from "Street, City, State Zip, Country"
                         parts = r['address'].split(',')
                         if len(parts) >= 3:
                             current_street = parts[0].strip()
                             current_city = parts[1].strip()
                             # Last part might be "State Zip" or "State Zip, Country"
                             state_zip_part = parts[2].strip().split(' ')
                             if len(state_zip_part) >= 1:
                                 current_state = state_zip_part[0]
                             if len(state_zip_part) >= 2:
                                 current_zip = " ".join(state_zip_part[1:]) # handle canadian zips with space? 
                     
                     
                     # Address Inputs
                     r_street = st.text_input("Street", value=current_street, key=f"r_st_{r['id']}")
                     
                     # City, State, Zip, Lat, Lon on one line
                     # Ratios approx: City (flexible), State(3ch), Zip(5ch), Lat(9ch), Lon(9ch)
                     # Using weights: 6, 1, 1.5, 2.5, 2.5
                     col_c1, col_c2, col_c3, col_c4, col_c5 = st.columns([6, 1, 1.5, 2.5, 2.5])
                     with col_c1:
                        r_city = st.text_input("City", value=current_city, key=f"r_city_{r['id']}")
                     with col_c2:
                        r_state = st.text_input("State", value=current_state, key=f"r_state_{r['id']}")
                     with col_c3:
                        r_zip = st.text_input("Zip Code", value=current_zip, key=f"r_zip_{r['id']}")
                     
                     current_lat = ""
                     current_lon = ""
                     if r.get('coordinates'):
                         current_lat = str(r['coordinates'][0])
                         current_lon = str(r['coordinates'][1])

                     with col_c4:
                         r_lat = st.text_input("Lat", value=current_lat, key=f"r_lat_{r['id']}")
                     with col_c5:
                         r_lon = st.text_input("Lon", value=current_lon, key=f"r_lon_{r['id']}")

                     # Phone/Email
                     col_k1, col_k2 = st.columns(2)
                     with col_k1:
                         r_phone = st.text_input("Phone", value=r.get('phone', ''), key=f"r_phone_{r['id']}")
                     with col_k2:
                         r_email = st.text_input("Email", value=r.get('email', ''), key=f"r_email_{r['id']}")

                     col_r1, col_r2 = st.columns(2)
                     with col_r1:
                        if st.button("Update Rep", key=f"r_upd_{r['id']}"):
                            new_g_id = next((g['id'] for g in groups if g['name'] == r_group_edit), None)
                            
                            # Parse Coords
                            new_coords = None
                            if r_lat and r_lon:
                                try:
                                    new_coords = [float(r_lat), float(r_lon)]
                                except ValueError:
                                    st.error("Latitude and Longitude must be valid numbers.")
                                    st.stop()
                            
                            tm.update_rep(
                                r['id'], 
                                name=r_name_edit, 
                                group_id=new_g_id,
                                street=r_street,
                                city=r_city,
                                state=r_state,
                                zip_code=r_zip,
                                phone=r_phone,
                                email=r_email,
                                coordinates=new_coords
                            )
                            st.success("Updated")
                            st.rerun()
                     with col_r2:
                         if st.button("Delete Rep", key=f"r_del_{r['id']}"):
                             tm.delete_rep(r['id'])
                             st.rerun()

        with col2:
            st.subheader("2. Define Territories")
            
            # Mode Switch
            mode = st.radio("Action", ["Create New", "Edit Existing"], horizontal=True)

            # Session State Init for Zip Input
            if "zip_input_content" not in st.session_state:
                st.session_state.zip_input_content = ""
            if "last_selected_state_filter" not in st.session_state:
                st.session_state.last_selected_state_filter = "None"
            if "last_edit_selection" not in st.session_state:
                st.session_state.last_edit_selection = None
            if "picker_z3_parent" not in st.session_state:
                st.session_state.picker_z3_parent = "None"
            
            t_id_to_edit = None
            default_name = ""
            default_reps = []
            default_states = []
            
            if mode == "Edit Existing":
                territories = tm.get_territories()
                t_names = [t['name'] for t in territories]
                selected_t_name = st.selectbox("Select Territory to Edit", t_names)
                
                if selected_t_name:
                    # Update session state if selection changes
                    if selected_t_name != st.session_state.last_edit_selection:
                         st.session_state.last_edit_selection = selected_t_name
                         # Load data into session variables
                         t_data = next((t for t in territories if t['name'] == selected_t_name), None)
                         if t_data:
                             st.session_state.zip_input_content = ", ".join(t_data['composition']['zip_codes'])

                    t_data = next((t for t in territories if t['name'] == selected_t_name), None)
                    if t_data:
                        t_id_to_edit = t_data['id']
                        default_name = t_data['name']
                        default_reps = [r['name'] for r in reps if r['id'] in t_data['rep_ids']]
                        default_states = [states[states['STATEFP'] == fp].iloc[0]['NAME'] for fp in t_data['composition']['states'] if not states[states['STATEFP'] == fp].empty]
            else:
                 # Create Mode
                 if st.session_state.last_edit_selection is not None:
                     # Reset if coming from Edit Mode
                     st.session_state.last_edit_selection = None
                     st.session_state.zip_input_content = ""

            with st.form("territory_form"):
                t_name = st.text_input("Territory Name", value=default_name)
                t_reps = st.multiselect("Assign Reps", [r['name'] for r in reps], default=default_reps)
                t_states = st.multiselect("Select States (Whole)", state_names, default=default_states)
                
                # Manual Zips + Range Support
                st.markdown("##### Partial States (3-Digit & 5-Digit Zips)")
                st.caption("Enter comma-separated values (e.g., '550, 90210') or ranges (e.g., '936-966').")
                
                # We will render the text area using the session_state variable `zip_input_content`
                # Bind directly to the session state key we are updating
                zip_input = st.text_area("Zip Codes", key="zip_input_content", help="e.g. 550, 551, 936-966, 90210")
                
                submitted = st.form_submit_button("Save Territory")
                
                if submitted:
                    if t_name:
                        t_rep_ids = [r['id'] for r in reps if r['name'] in t_reps]
                        t_state_fps = [states[states['NAME'] == n].iloc[0]['STATEFP'] for n in t_states]
                        
                        # Expand Ranges!
                        zips_list = expand_zip_codes(zip_input)
                        
                        if mode == "Create New":
                            tm.add_territory(t_name, t_rep_ids, t_state_fps, zips_list)
                            st.success(f"Created Territory: {t_name}")
                        else:
                            tm.update_territory(t_id_to_edit, t_name, t_rep_ids, t_state_fps, zips_list)
                            st.success(f"Updated Territory: {t_name}")
                        st.rerun()

            # Zip Picker Helper (Outside Form to allow interactivity)
            st.markdown("---")
            with st.expander("Zip Code Picker (Add to List)"):
                col_p1, col_p2 = st.columns(2)
                
                granularity = st.radio("Picker Mode", ["3-Digit Zips", "5-Digit Zips"], horizontal=True)
                
                with col_p1:
                    filter_state = st.selectbox("Select State to view Zips", ["None"] + state_names, key="picker_state")
                
                selected_codes_to_add = []
                if filter_state != "None":
                    fs_fp = states[states['NAME'] == filter_state].iloc[0]['STATEFP']
                    
                    if granularity == "3-Digit Zips":
                         if 'STATEFP' in zips3.columns:
                            z3_in_state = sorted(zips3[zips3['STATEFP'] == fs_fp]['ZCTA3'].unique().tolist())
                            with col_p2:
                                selected_codes_to_add = st.multiselect("Select 3-Digit Zips", z3_in_state, key="picker_multiselect")
                    else: # 5-Digit Mode
                         # Step 1: Select 3-Digit Parent
                         if 'STATEFP' in zips3.columns:
                            z3_in_state = sorted(zips3[zips3['STATEFP'] == fs_fp]['ZCTA3'].unique().tolist())
                            
                            parent_z3 = st.selectbox("Select 3-Digit Area", ["None"] + z3_in_state, key="picker_z3_parent")
                            
                            if parent_z3 != "None":
                                # Filter Zips5 by parent (starts with)
                                # Zips5 table 'ZCTA5' column
                                z5_candidates = sorted(zips5[zips5['ZCTA5'].str.startswith(parent_z3)]['ZCTA5'].unique().tolist())
                                with col_p2:
                                     selected_codes_to_add = st.multiselect("Select 5-Digit Zips", z5_candidates, key="picker_multiselect")

                st.button("Add Selected to Input", on_click=add_zips_callback)

            st.divider()
            st.subheader("Existing Territories (Delete)")
            territories = tm.get_territories()
            t_names_del = sorted([t['name'] for t in territories])
            selected_t_del = st.selectbox("Select Territory to Delete", ["None"] + t_names_del)
            
            if selected_t_del != "None":
                 t_del = next((t for t in territories if t['name'] == selected_t_del), None)
                 if t_del:
                     st.write(f"Selected: **{t_del['name']}**")
                     if st.button("Confirm Delete Territory", key=f"del_t_{t_del['id']}"):
                         tm.delete_territory(t_del['id'])
                         st.success(f"Deleted {t_del['name']}")
                         st.rerun()

if __name__ == "__main__":
    main()
