import streamlit as st
import requests
import json
import time
import folium
from streamlit_folium import st_folium

API_URL = "http://localhost:8000"

st.set_page_config(page_title="Sahaaya Claim Agent", page_icon="🏥", layout="wide")

st.title("🏥 Sahaaya Claim Agent")
st.markdown("Your digital case worker for government healthcare benefits.")

# Session State Initialization
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "current_intent" not in st.session_state:
    st.session_state.current_intent = None
if "recommended_schemes" not in st.session_state:
    st.session_state.recommended_schemes = []
if "selected_scheme" not in st.session_state:
    st.session_state.selected_scheme = None
if "eligibility" not in st.session_state:
    st.session_state.eligibility = None
if "action_plan" not in st.session_state:
    st.session_state.action_plan = None
if "hospitals_data" not in st.session_state:
    st.session_state.hospitals_data = None

# Sidebar for status
with st.sidebar:
    st.header("Case Progress")
    st.checkbox("Intent Parsed", value=st.session_state.current_intent is not None, disabled=True)
    st.checkbox("Scheme Selected", value=st.session_state.selected_scheme is not None, disabled=True)
    st.checkbox("Eligibility Checked", value=st.session_state.eligibility is not None, disabled=True)
    st.checkbox("Action Plan Ready", value=st.session_state.action_plan is not None, disabled=True)
    
    if st.button("Reset Session"):
        for key in st.session_state.keys():
            del st.session_state[key]
        st.rerun()

# 1. Chat Interface
st.subheader("1. Describe your medical need")
user_input = st.chat_input("Enter your request (e.g., 'Mere baap ko kidney operation chahiye, hum garib hain')")

if user_input:
    st.session_state.chat_history.append({"role": "user", "content": user_input})
    
    with st.spinner("Analyzing intent and finding schemes..."):
        try:
            response = requests.post(f"{API_URL}/api/chat", json={"message": user_input})
            if response.status_code == 200:
                data = response.json()
                st.session_state.current_intent = data.get("intent")
                st.session_state.recommended_schemes = data.get("recommended_schemes")
                st.session_state.chat_history.append({"role": "assistant", "content": f"Found {len(st.session_state.recommended_schemes)} potential schemes."})
            else:
                st.error("Failed to communicate with the backend.")
        except requests.exceptions.ConnectionError:
            st.error("Backend server is not running. Please start the FastAPI server.")

# Display Chat History
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 2. Scheme Recommendation & Selection
if st.session_state.recommended_schemes:
    st.subheader("2. Recommended Schemes")
    cols = st.columns(len(st.session_state.recommended_schemes) or 1)
    for idx, scheme in enumerate(st.session_state.recommended_schemes):
        with cols[idx]:
            st.info(f"**{scheme.get('name')}**")
            st.progress(scheme.get('match_confidence', 0) / 100)
            st.write(f"Confidence: {scheme.get('match_confidence')}%")
            if st.button(f"Select {scheme.get('scheme_id')}", key=f"sel_{idx}"):
                st.session_state.selected_scheme = scheme
                st.rerun()

# 3. Eligibility Check
if st.session_state.selected_scheme and not st.session_state.eligibility:
    st.subheader(f"3. Eligibility Check for {st.session_state.selected_scheme['name']}")
    with st.spinner("Checking eligibility..."):
        time.sleep(1) # Fake delay for UX
        try:
            response = requests.post(f"{API_URL}/api/eligibility", json={
                "intent": st.session_state.current_intent,
                "scheme": st.session_state.selected_scheme
            })
            if response.status_code == 200:
                st.session_state.eligibility = response.json()
                st.rerun()
        except requests.exceptions.ConnectionError:
            st.error("Backend server is not running.")

if st.session_state.eligibility:
    st.success(f"Status: {st.session_state.eligibility.get('status')} (Confidence: {st.session_state.eligibility.get('confidence_score')}%)")
    st.write(f"Reason: {st.session_state.eligibility.get('reason')}")

# 4. Action Plan
if st.session_state.eligibility and not st.session_state.action_plan:
    if st.button("Generate Action Plan"):
        with st.spinner("Generating executable plan..."):
            try:
                response = requests.post(f"{API_URL}/api/plan", json={
                    "intent": st.session_state.current_intent,
                    "scheme": st.session_state.selected_scheme,
                    "eligibility": st.session_state.eligibility,
                    "documents": [] # Skip docs for simple demo
                })
                if response.status_code == 200:
                    st.session_state.action_plan = response.json()
                
                # Fetch hospitals
                location = st.session_state.current_intent.get('location', 'India')
                hosp_response = requests.post(f"{API_URL}/api/hospitals", json={
                    "location": location,
                    "scheme_id": st.session_state.selected_scheme.get("scheme_id", "default")
                })
                if hosp_response.status_code == 200:
                    st.session_state.hospitals_data = hosp_response.json()
                    
                st.rerun()
            except requests.exceptions.ConnectionError:
                st.error("Backend server is not running.")

if st.session_state.action_plan:
    st.subheader("4. Action Plan & Next Steps")
    
    # Render map if available
    if st.session_state.hospitals_data:
        st.write("### Nearest Empanelled Hospitals")
        center = st.session_state.hospitals_data['center']
        m = folium.Map(location=[center['lat'], center['lon']], zoom_start=13)
        for h in st.session_state.hospitals_data['hospitals']:
            folium.Marker(
                [h['lat'], h['lon']], 
                popup=f"<b>{h['name']}</b><br>Distance: {h['distance_km']}km<br>Hours: {h['hours']}",
                tooltip=h['name'],
                icon=folium.Icon(color="red", icon="hospital", prefix="fa")
            ).add_to(m)
        st_folium(m, width=700, height=400)
    
    plan_steps = st.session_state.action_plan.get("plan", [])
    
    for idx, step in enumerate(plan_steps):
        with st.expander(f"Step {idx+1}: {step.get('step')}", expanded=True):
            st.write(step.get('description'))
            if step.get('auto_executable'):
                st.markdown(f"**Draft Message:**\n```\n{step.get('communication_draft')}\n```")
                if st.button("Send Now", key=f"send_{idx}"):
                    st.toast("Message Dispatched!")
            else:
                st.warning("Action Required: Please complete this step manually.")
