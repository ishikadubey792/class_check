import streamlit as st
import base64
import os

def get_image_base64(relative_path):
    """
    Resolves the absolute file system path of a project image and converts it 
    into a Base64-encoded string compatible with HTML img inline sources.
    """
    current_dir = os.path.dirname(os.path.abspath(__file__))
    # Traverse directory tree to find project root directory
    project_root = os.path.dirname(os.path.dirname(current_dir))
    abs_path = os.path.join(project_root, relative_path)
    
    if os.path.exists(abs_path):
        with open(abs_path, "rb") as image_file:
            return f"data:image/png;base64,{base64.b64encode(image_file.read()).decode()}"
    return ""

def header_home():
    """
    Renders the large prominent header badge for the main home portal.
    Features centered alignment, white title gradients, and uppercase taglines.
    """
    logo_base64 = get_image_base64("src/images/class_check_logo.png")
    st.markdown(f"""<div style="display: flex; flex-direction: column; justify-content: center; align-items: center; margin: 40px 0 20px 0; gap: 12px; white-space: nowrap;">
<img src="{logo_base64}" style="height: 110px; width: auto; object-fit: contain; filter: drop-shadow(0 6px 16px rgba(255, 255, 255, 0.15));"/>
<!-- Title with Brand Accent Colors -->
<h1 style="font-family: 'Outfit', 'Inter', sans-serif; font-size: 46px; font-weight: 800; margin: 0; letter-spacing: -1.5px; line-height: 1.1; text-align: center; background: linear-gradient(135deg, #FFFFFF 40%, #B8C0FF 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Class<span style="background: linear-gradient(135deg, #FFD338 0%, #FFB703 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">Check</span></h1>
<!-- Sleek Tagline -->
<p style="font-family: 'Outfit', sans-serif; font-size: 14px; font-weight: 500; color: #C7D2FE; letter-spacing: 1px; margin: 0; text-transform: uppercase; opacity: 0.85;">Smart Attendance • Made Effortless</p>
</div>""", unsafe_allow_html=True)    

def header_dashboard():
    """
    Renders the compact header component for the internal dashboards.
    Displays a glassmorphic bordered row containing the logo and brand name.
    """
    logo_base64 = get_image_base64("src/images/class_check_logo.png")
    st.markdown(f"""<div style="display: inline-flex; align-items: center; gap: 10px; background: rgba(255, 255, 255, 0.25); border: 1px solid rgba(255, 255, 255, 0.4); border-radius: 14px; padding: 6px 14px; backdrop-filter: blur(10px); width: max-content; min-width: max-content; white-space: nowrap; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);"><img src="{logo_base64}" style="height: 45px; width: auto; object-fit: contain; filter: drop-shadow(0 2px 6px rgba(88, 101, 242, 0.25));"/><span style="font-family: 'Outfit', 'Inter', sans-serif; font-size: 22px; font-weight: 700; color: #5865F2; letter-spacing: -0.5px; line-height: 1;">Class Check</span></div>""", unsafe_allow_html=True)    



