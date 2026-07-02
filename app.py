

import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import altair as alt
import os

from simple_model import InfectioTraceModel
from models import DataGenerator
from config import DISEASES

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="InfectioTrace 2D",
    page_icon="🦠",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
    .block-container { 
        padding-top: 2rem;
        padding-bottom: 1rem;
    }
    h1 { 
        margin-bottom: 0.5rem;
        font-size: 2rem;
    }
    .stMetric { 
        background-color: #f8f9fa; 
        border: 1px solid #e9ecef; 
        border-radius: 6px; 
        padding: 10px;
    }
    
    /* OVERRIDE FOR AUTO-GENERATED STREAMLIT CLASS */
    .st-emotion-cache-efbu8t {
        color: black !important;
    }

    [data-testid="stDecoration"] { display: none; }
    [data-testid="stToolbar"] { display: none; }
</style>
""", unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.title(" InfectioTrace")
    st.caption("v3.1 | 2D Map with Exact Locations")
    st.write("---")
    
    # DATA SOURCE
    st.subheader(" Data Source")
    data_source = st.radio("Select Source", ["Generate New Data", "Use Sample Data", "Upload CSV"])
    
    file_path = None
    
    if data_source == "Use Sample Data":
        file_path = "data/sample_data.csv"
        if os.path.exists(file_path):
            st.success(" Sample data loaded")
        else:
            st.warning(" data/sample_data.csv not found")
    
    elif data_source == "Generate New Data":
        rows = st.number_input("Population Size", 500, 5000, 1000, step=500)
        if st.button(" Generate Data", type="primary"):
            with st.spinner("Generating..."):
                try:
                    patient_data = DataGenerator.generate_patients(
                        n_patients=rows,
                        create_clusters=True,
                        n_clusters=min(5, rows // 200)
                    )
                    file_path = "generated_data.csv"
                    patient_data.to_csv(file_path, index=False)
                    st.session_state['data_path'] = file_path
                    st.success(f" Generated {rows} patients!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Generation error: {e}")
        
        if 'data_path' in st.session_state:
            file_path = st.session_state['data_path']

    elif data_source == "Upload CSV":
        st.markdown("###  Upload Your Data")
        
        # Instructions in expandable section
        with st.expander(" CSV Format Requirements", expanded=False):
            st.markdown("""
            **Required Columns:**
            - `age` - Patient age (integer)
            - `gender` - M/F/Other
            - `symptoms` - Comma-separated symptoms in quotes
            - `lat` - Latitude (decimal degrees)
            - `lng` - Longitude (decimal degrees)
            - `date` - Date in YYYY-MM-DD format
            - `state` - State/region name
            
            **Optional Columns:**
            - `patient_id` - Unique identifier
            - `address` - Full address
            
            **Example CSV:**
            ```
            age,gender,symptoms,lat,lng,date,state
            45,M,"fever,cough",28.7041,77.1025,2024-11-20,Delhi
            30,F,"headache,nausea",19.0760,72.8777,2024-11-21,Maharashtra
            ```
            """)
        
        # Optionally generate a sample CSV for the user to try
        st.markdown("** Don't have a CSV? Generate a sample:**")
        col1, col2 = st.columns([3, 1])
        with col1:
            sample_size = st.select_slider(
                "Sample size",
                options=[50, 100, 200, 500, 1000],
                value=100,
                label_visibility="collapsed"
            )
        with col2:
            if st.button(" Download Sample", key="download_sample"):
                from models import DataGenerator
                sample_data = DataGenerator.generate_patients(
                    n_patients=sample_size, 
                    create_clusters=True,
                    n_clusters=2
                )
                csv_data = sample_data.to_csv(index=False)
                st.download_button(
                    label="💾 Save CSV",
                    data=csv_data,
                    file_name=f"sample_patients_{sample_size}.csv",
                    mime="text/csv",
                    key="save_sample"
                )
        
        st.write("---")
        
        # File uploader
        st.markdown("**📁 Select your CSV file:**")
        uploaded_file = st.file_uploader(
            "Choose a CSV file",
            type=['csv'],
            label_visibility="collapsed",
            key="csv_uploader"
        )
        
        if uploaded_file:
            with st.spinner("🔄 Processing your file..."):
                try:
                    
                    file_path = "uploaded_data.csv"
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    
                    import pandas as pd
                    test_df = pd.read_csv(file_path)
                    required_cols = ['age', 'gender', 'symptoms', 'lat', 'lng', 'date', 'state']
                    missing_cols = [col for col in required_cols if col not in test_df.columns]
                    
                    if missing_cols:
                        st.error(f" **Missing Required Columns**")
                        st.warning(f"Your CSV is missing: **{', '.join(missing_cols)}**")
                        with st.expander("See required format"):
                            st.code(f"Required: {', '.join(required_cols)}", language=None)
                        os.remove(file_path)
                    else:
                        
                        st.success(f" **Successfully uploaded {len(test_df)} patients!**")
                        
                        
                        with st.expander(" Preview Data (first 5 rows)", expanded=True):
                            st.dataframe(test_df.head(), use_container_width=True)
                        
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Patients", len(test_df))
                        with col2:
                            st.metric("Columns", len(test_df.columns))
                        with col3:
                            unique_states = test_df['state'].nunique()
                            st.metric("States", unique_states)
                        
                        
                        st.session_state['data_path'] = file_path
                        st.session_state['last_file'] = None  
                        
                        
                        if st.button(" Analyze This Data", type="primary", key="analyze_uploaded"):
                            st.rerun()
                        
                except Exception as e:
                    st.error(f" **Error reading CSV file**")
                    st.exception(e)
                    if os.path.exists(file_path):
                        os.remove(file_path)
        
        
        elif 'data_path' in st.session_state and st.session_state['data_path'] == "uploaded_data.csv":
            file_path = st.session_state['data_path']
            if os.path.exists(file_path):
                import pandas as pd
                df = pd.read_csv(file_path)
                
                st.info(f" **Currently using uploaded file**")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Patients", len(df))
                with col2:
                    st.metric("Columns", len(df.columns))
                with col3:
                    st.metric("States", df['state'].nunique())
                
                # Preview current data
                with st.expander(" View Current Data"):
                    st.dataframe(df.head(10), use_container_width=True)
                
                # Action buttons
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button(" Re-analyze", key="reanalyze"):
                        st.session_state['last_file'] = None
                        st.rerun()
                with col_b:
                    if st.button(" Clear Data", key="clear_data"):
                        if os.path.exists(file_path):
                            os.remove(file_path)
                        del st.session_state['data_path']
                        if 'model_results' in st.session_state:
                            del st.session_state['model_results']
                        st.rerun()

    st.write("---")
    
    
    st.subheader("🔍 Display Options")
    view_mode = st.selectbox("Show", ["All Diagnosed", "Clusters Only", "All Patients"])


if file_path and os.path.exists(file_path):
    
    # RUN ANALYSIS
    if 'model_results' not in st.session_state or st.session_state.get('last_file') != file_path:
        with st.spinner("Analyzing data..."):
            try:
                params = {'radius': 20, 'days': 14, 'min_size': 5}
                model = InfectioTraceModel(file_path, params)
                model.step()
                
                st.session_state['model_results'] = {
                    'agents': model.agents_list,
                    'outbreaks': model.outbreaks,
                    'total': len(model.agents_list)
                }
                st.session_state['last_file'] = file_path
            except Exception as e:
                st.error(f"Error during analysis: {e}")
                import traceback
                st.code(traceback.format_exc())
                st.stop()
    
    # Get results from session state
    results = st.session_state['model_results']
    agents_list = results['agents']
    outbreaks = results['outbreaks']

    # COLOR MAPPING
    COLORS = {
        'COVID-19': [231, 76, 60, 200],
        'Dengue': [243, 156, 18, 200],
        'Malaria': [155, 89, 182, 200],
        'Typhoid': [52, 152, 219, 200],
        'Influenza': [26, 188, 156, 200],
        'Cholera': [230, 126, 34, 200],
        'Tuberculosis': [192, 57, 43, 200],
        'Common_Cold': [149, 165, 166, 200],
        'Unknown': [108, 117, 125, 150],
        'Healthy': [200, 200, 200, 50]
    }

    
    agent_data = []
    for agent in agents_list:
        is_cluster = agent.cluster_id != -1 and agent.cluster_id is not None
        is_diseased = agent.disease and agent.disease not in ["Healthy", "Unknown"]
        
        # Apply filters
        if view_mode == "Clusters Only" and not is_cluster:
            continue
        if view_mode == "All Diagnosed" and not is_diseased:
            continue
        
        disease = agent.disease or "Unknown"
        color = COLORS.get(disease, [100, 100, 100, 150])
        
       
        if is_cluster:
            height = 5000
            radius = 8000
        elif is_diseased:
            height = 2000
            radius = 5000
        else:
            height = 500
            radius = 2000

        agent_data.append({
            "lat": agent.lat,
            "lng": agent.lng,
            "disease": disease,
            "status": " Cluster" if is_cluster else " Case" if is_diseased else "Normal",
            "cluster_id": str(agent.cluster_id) if is_cluster else "None",
            "color": color,
            "radius": radius,
            "height": height,
            "state": agent.state,
            "age": agent.age,
            "gender": agent.gender
        })
    
    df_viz = pd.DataFrame(agent_data)

    
    st.title("🛡️ InfectioTrace Command Center")
    
    diseased_count = len([a for a in agent_data if a['disease'] not in ['Healthy', 'Unknown']])
    cluster_count = len(outbreaks)
    
    st.caption(f"Monitoring {len(df_viz):,} entities | {diseased_count:,} diagnosed | {cluster_count} active clusters")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Patients", len(df_viz))
    
    with col2:
        st.metric("Diagnosed Cases", diseased_count)
    
    with col3:
        st.metric("Active Clusters", cluster_count)
    
    with col4:
        if diseased_count > 0:
            diseased_df = df_viz[df_viz['disease'].isin(list(COLORS.keys())) & (df_viz['disease'] != 'Healthy')]
            if not diseased_df.empty:
                top_disease = diseased_df['disease'].mode()
                top_d = top_disease[0] if len(top_disease) > 0 else "None"
                st.metric("Top Threat", top_d)
            else:
                st.metric("Top Threat", "None")
        else:
            st.metric("Top Threat", "None")

    st.write("---")

    
    if not df_viz.empty:
        tab1, tab2, tab3 = st.tabs([" 2D Map", " Analytics", "Clusters"])

        with tab1:
            st.markdown("### Interactive 2D Disease Map")
            st.caption(" Drag to pan | Scroll to zoom | Click on markers for details")
            
            
            cluster_layers = []
            if outbreaks:
                cluster_data = []
                for cluster in outbreaks:
                    cluster_data.append({
                        'lat': cluster['center_lat'],
                        'lng': cluster['center_lng'],
                        'radius': cluster.get('radius_km', 20) * 1000, 
                        'color': COLORS.get(cluster['disease'], [231, 76, 60])[:3] + [80],  
                        'disease': cluster['disease'],
                        'size': cluster['size']
                    })
                
                # Cluster boundary circles
                cluster_circle_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=cluster_data,
                    get_position='[lng, lat]',
                    get_radius='radius',
                    get_fill_color='color',
                    get_line_color=[255, 255, 255, 100],
                    line_width_min_pixels=2,
                    pickable=True,
                    stroked=True,
                    filled=True,
                    radius_scale=1,
                    radius_min_pixels=20,
                    radius_max_pixels=500,
                )
                
                # Cluster center markers
                cluster_center_layer = pdk.Layer(
                    "ScatterplotLayer",
                    data=cluster_data,
                    get_position='[lng, lat]',
                    get_radius=5000,  
                    get_fill_color=[255, 0, 0, 255],  
                    get_line_color=[255, 255, 255, 255],
                    line_width_min_pixels=3,
                    pickable=True,
                    stroked=True,
                    filled=True,
                    radius_min_pixels=12,
                    radius_max_pixels=20,
                )
                
                cluster_layers = [cluster_circle_layer, cluster_center_layer]
            
            # Main patient markers
            patient_layer = pdk.Layer(
                "ScatterplotLayer",
                data=df_viz,
                get_position='[lng, lat]',
                get_radius='radius',
                get_fill_color='color',
                get_line_color=[255, 255, 255, 200],
                line_width_min_pixels=1,
                pickable=True,
                stroked=True,
                filled=True,
                radius_scale=1,
                radius_min_pixels=4,
                radius_max_pixels=25,
                auto_highlight=True,
            )
            
            # View state - start at India overview
            center_lat = df_viz['lat'].mean() if len(df_viz) > 0 else 20.5937
            center_lng = df_viz['lng'].mean() if len(df_viz) > 0 else 78.9629
            
            view_state = pdk.ViewState(
                latitude=center_lat,
                longitude=center_lng,
                zoom=5,  
                pitch=0,  
                bearing=0,
                min_zoom=2,
                max_zoom=20  
            )
            
            # Enhanced tooltip with exact location
            tooltip = {
                "html": """
                <div style='background-color: rgba(0, 0, 0, 0.9); padding: 12px; border-radius: 8px; border: 2px solid white;'>
                    <div style='font-size: 14px; font-weight: bold; margin-bottom: 8px; color: #FFD700;'>{disease}</div>
                    <div style='font-size: 12px; line-height: 1.6;'>
                        <b>Status:</b> {status}<br/>
                        <b>Location:</b> {state}<br/>
                        <b>Coordinates:</b> {lat:.4f}, {lng:.4f}<br/>
                        <b>Cluster ID:</b> {cluster_id}<br/>
                        <b>Patient:</b> {age} yrs, {gender}<br/>
                    </div>
                </div>
                """,
                "style": {
                    "backgroundColor": "transparent",
                    "color": "white",
                }
            }

            # Render map with all layers
            all_layers = cluster_layers + [patient_layer]
            
            deck = pdk.Deck(
                layers=all_layers,
                initial_view_state=view_state,
                tooltip=tooltip,
                map_style=pdk.map_styles.LIGHT 
            )
            
            st.pydeck_chart(deck)
            
            
            st.markdown("##### Map Legend & Controls")
            
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                st.markdown("**Markers:**")
                st.markdown(" **Red circle** = Cluster center")
                st.markdown(" **Light circle** = Cluster boundary")
                st.markdown(" **Colored dots** = Individual patients")
            
            with col_b:
                st.markdown("**Zoom Tips:**")
                st.markdown("• **Zoom 5-7**: State overview")
                st.markdown("• **Zoom 8-12**: City level")
                st.markdown("• **Zoom 13+**: Street level (exact locations)")
            
            with col_c:
                st.markdown("**Marker Sizes:**")
                st.markdown("• **Small** = Healthy/Unknown")
                st.markdown("• **Medium** = Diagnosed cases")
                st.markdown("• **Large** = Cluster members")
            
            
            if outbreaks:
                st.info(f" **Tip:** Scroll to zoom in on the {len(outbreaks)} cluster(s) to see exact patient locations and coordinates!")

        with tab2:
            c1, c2 = st.columns(2)
            
            with c1:
                st.markdown("##### Disease Distribution")
                diseased_data = df_viz[df_viz['disease'].isin(list(COLORS.keys())) & (df_viz['disease'] != 'Healthy')]
                
                if not diseased_data.empty:
                    chart_data = diseased_data['disease'].value_counts().reset_index()
                    chart_data.columns = ['Disease', 'Count']
                    
                    # Create color mapping for Altair
                    def rgb_to_hex(color_list):
                        return "#{:02x}{:02x}{:02x}".format(color_list[0], color_list[1], color_list[2])
                    
                    domain = list(COLORS.keys())
                    range_colors = [rgb_to_hex(COLORS.get(d, [0,0,0])) for d in domain]

                    chart = alt.Chart(chart_data).mark_bar().encode(
                        x=alt.X('Count:Q', title='Number of Cases'),
                        y=alt.Y('Disease:N', sort='-x', title='Disease'),
                        color=alt.Color('Disease:N', 
                            scale=alt.Scale(domain=domain, range=range_colors),
                            legend=None
                        ),
                        tooltip=['Disease', 'Count']
                    ).properties(height=400)
                    
                    st.altair_chart(chart, width='stretch')
                else:
                    st.info("No disease data to display")

            with c2:
                st.markdown("##### Geographic Impact")
                if not diseased_data.empty:
                    state_data = diseased_data['state'].value_counts().reset_index()
                    state_data.columns = ['State', 'Count']
                    
                    chart_s = alt.Chart(state_data.head(10)).mark_bar().encode(
                        x=alt.X('Count:Q', title='Number of Cases'),
                        y=alt.Y('State:N', sort='-x', title='State'),
                        color=alt.value('#e74c3c'),
                        tooltip=['State', 'Count']
                    ).properties(height=400)
                    
                    st.altair_chart(chart_s, width='stretch')
                else:
                    st.info("No geographic data to display")
            
            # Disease summary table
            st.markdown("##### Disease Summary")
            if not diseased_data.empty:
                summary = diseased_data.groupby('disease', as_index=False).agg({
                    'age': 'mean',
                    'state': 'nunique',
                    'lat': 'count'  
                })
                summary.columns = ['Disease', 'Avg Age', 'States Affected', 'Total Cases']
                summary['Avg Age'] = summary['Avg Age'].round(1)
                st.dataframe(summary, use_container_width=True, hide_index=True)

        with tab3:
            st.markdown("##### Detected Outbreak Clusters")
            
            if outbreaks:
                st.success(f" {len(outbreaks)} active outbreak clusters detected!")
                
                for cluster in outbreaks:
                    disease = cluster['disease']
                    color_hex = "#{:02x}{:02x}{:02x}".format(*COLORS.get(disease, [231, 76, 60])[:3])
                    
                    with st.expander(f" Cluster {cluster['cluster_id']}: {disease} ({cluster['size']} cases)"):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"**Disease:** {disease}")
                            st.markdown(f"**Cases:** {cluster['size']}")
                            st.markdown(f"**States:** {cluster.get('states', 'N/A')}")
                        
                        with col2:
                            st.markdown(f"**Center:** {cluster.get('center_lat', 0):.4f}, {cluster.get('center_lng', 0):.4f}")
                            st.markdown(f"**Radius:** {cluster.get('radius_km', 'N/A')} km *(Haversine)*")
                            st.markdown(f"**Date Range:** {cluster.get('date_range', ('N/A', 'N/A'))[0]} to {cluster.get('date_range', ('N/A', 'N/A'))[1]}")
                        
                        
                        cluster_agents = [a for a in agents_list if a.cluster_id == cluster['cluster_id']]
                        if cluster_agents:
                            cluster_df = pd.DataFrame([{
                                'Patient ID': a.id,
                                'Age': a.age,
                                'Gender': a.gender,
                                'State': a.state,
                                'Confidence': f"{a.confidence:.2%}" if a.confidence else "N/A"
                            } for a in cluster_agents[:10]])  
                            
                            st.dataframe(cluster_df, use_container_width=True, hide_index=True)
                            
                            if len(cluster_agents) > 10:
                                st.caption(f"Showing 10 of {len(cluster_agents)} patients in this cluster")
            else:
                st.info(" No outbreak clusters detected. System nominal.")

    else:
        st.warning("No data matches the current filter settings.")

else:
    st.info(" Use the sidebar to load or generate data to begin analysis.")
    
