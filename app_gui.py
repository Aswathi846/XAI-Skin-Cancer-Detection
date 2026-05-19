import streamlit as st
import requests
from PIL import Image
import io
import time

st.set_page_config(page_title="Skin Cancer AI Diagnostic", layout="wide")

st.title("🩺 Clinical AI Diagnostic Assistant")
st.write("Upload a dermoscopic image to get an AI-powered diagnosis and localization heatmap.")

API_URL = "http://127.0.0.1:8000"

# 1. Sidebar for Server Status with Retry Loop (Handles container startup delays)
st.sidebar.header("System Status")

def check_api_connection(url, max_retries=3, delay=2):
    for _ in range(max_retries):
        try:
            # Check the OpenAPI docs endpoint for a quick health check
            response = requests.get(f"{url}/docs", timeout=2)
            if response.status_code == 200:
                return True
        except requests.exceptions.ConnectionError:
            time.sleep(delay)
    return False

if check_api_connection(API_URL):
    st.sidebar.success("API Server: Connected")
else:
    st.sidebar.error("API Server: Disconnected (Please run main.py)")

# 2. File Uploader
uploaded_file = st.file_uploader("Choose a lesion image...", type=["jpg", "jpeg", "png"])

if uploaded_file is not None:
    # Display the uploaded image
    col1, col2 = st.columns(2)
    
    with col1:
        # UPDATED: Replaced use_container_width with width="stretch"
        st.image(uploaded_file, caption="Uploaded Image", width="stretch")
    
    if st.button("Run Diagnostic"):
        with st.spinner('Analyzing...'):
            # Convert uploaded file to format FastAPI expects
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
            
            # Send to your FastAPI server
            try:
                response = requests.post(f"{API_URL}/diagnose", files=files)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    with col2:
                        st.subheader(f"Diagnosis: {result['diagnosis']}")
                        st.write(f"**Confidence:** {result['confidence']}")
                        
                        # FIX: Instead of pointing the browser to 127.0.0.1, the backend 
                        # fetches the image internally and loads it directly into Streamlit memory
                        full_img_url = f"{API_URL}{result['report_url']}"
                        img_response = requests.get(full_img_url)
                        
                        if img_response.status_code == 200:
                            report_image = Image.open(io.BytesIO(img_response.content))
                            # UPDATED: Replaced use_column_width with width="stretch"
                            st.image(report_image, caption="AI Interpretability Report", width="stretch")
                        else:
                            st.error("Failed to load the generated interpretability map.")
                else:
                    st.error("Diagnostic Failed. Please check the API server logs.")
            except Exception as e:
                st.error(f"Could not connect to backend server: {str(e)}")