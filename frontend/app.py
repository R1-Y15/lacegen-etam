"""
Streamlit frontend for LaceGen ETAM.
"""

import streamlit as st
import requests
import base64
import io
from PIL import Image


# Page configuration
st.set_page_config(
    page_title="LaceGen ETAM - AI Lace Generator",
    page_icon="🎯",
    layout="centered"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        margin-bottom: 2rem;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown('<p class="main-header">🎯 LaceGen ETAM</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">AI Lace Generator MVP</p>', unsafe_allow_html=True)

# Backend API URL
API_URL = st.sidebar.text_input(
    "Backend API URL",
    value="http://localhost:8000",
    help="URL of the FastAPI backend"
)

# Check backend connection
try:
    response = requests.get(f"{API_URL}/health", timeout=2)
    if response.status_code == 200:
        st.sidebar.success("✅ Backend connected")
    else:
        st.sidebar.warning("⚠️ Backend responded with error")
except requests.exceptions.RequestException:
    st.sidebar.error("❌ Backend not reachable. Make sure it's running on port 8000.")


# Main interface
st.markdown("### Generate Lace Trim")

# Theme input
theme = st.text_input(
    "Enter theme word",
    placeholder="e.g., Chat, Rose, Butterfly...",
    help="Enter a single word that will inspire the lace design"
)

# Generate button
if st.button("🎨 Generate Lace", type="primary", use_container_width=True):
    if not theme or not theme.strip():
        st.error("Please enter a theme word")
    else:
        with st.spinner("Generating lace... This may take a minute."):
            try:
                # Call backend API
                response = requests.post(
                    f"{API_URL}/generate",
                    json={"theme": theme.strip()},
                    timeout=300  # 5 minutes timeout for generation
                )
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data["success"]:
                        # Decode base64 image
                        image_bytes = base64.b64decode(data["image_base64"])
                        image = Image.open(io.BytesIO(image_bytes))
                        
                        # Display image
                        st.success(f"✅ {data['message']}")
                        st.image(image, caption=f"Lace design: {theme}", use_container_width=True)
                        
                        # Download button
                        st.download_button(
                            label="📥 Download PNG",
                            data=image_bytes,
                            file_name=f"lace_{theme.lower().replace(' ', '_')}.png",
                            mime="image/png",
                            use_container_width=True
                        )
                    else:
                        st.error(f"Generation failed: {data.get('message', 'Unknown error')}")
                
                elif response.status_code == 400:
                    st.error("Invalid request. Please check your theme input.")
                else:
                    error_msg = response.json().get("detail", "Unknown error")
                    st.error(f"Error: {error_msg}")
            
            except requests.exceptions.Timeout:
                st.error("Request timed out. Generation may take longer than expected.")
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to backend: {str(e)}")
            except Exception as e:
                st.error(f"Unexpected error: {str(e)}")


# Information section
with st.expander("ℹ️ About LaceGen ETAM"):
    st.markdown("""
    **LaceGen ETAM** is an AI-powered lace generator for lingerie design.
    
    **Features:**
    - Generates realistic lace trim based on theme words
    - 2048x2048px output with transparent background
    - Scalloped edges (top & bottom)
    - Vertically symmetric design
    - Horizontally seamless pattern
    - White embroidery on nude mesh
    
    **Technical Details:**
    - Backend: FastAPI with Stable Diffusion XL
    - Frontend: Streamlit
    - Output: PNG with alpha channel
    - Standard width: 16 cm (2048px)
    """)


# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #999;'>LaceGen ETAM MVP - For internal use</p>",
    unsafe_allow_html=True
)

