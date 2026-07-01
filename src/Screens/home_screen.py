# Import Streamlit and common UI layout assets
import streamlit as st
from src.components.header import header_home
from src.ui.base_layout import style_base_layout, style_background_home
from src.components.footer import footer_home

def home_screen():
    """
    Renders the Class Check system welcome/landing screen.
    Allows users to select between the 'Student Portal' or 'Teacher Portal'.
    """
    # Render portal home header and initialize styling configurations
    header_home()
    style_background_home()
    style_base_layout()
    
    # Render choice layout: Student Portal vs Teacher Portal
    col1, col2 = st.columns(2, gap='large')

    with col1:
        st.header("I'm Student")
        st.image("https://i.ibb.co/844D9Lrt/mascot-student.png", width=120)
        # Select student login type and reload app to show student views
        if st.button('Student Portal :material/arrow_outward:', type='primary'):
            st.session_state['login_type'] = 'student'
            st.rerun()
    
    with col2:
        st.header("I'm Teacher")
        st.image("https://i.ibb.co/CsmQQV6X/mascot-prof.png", width=145)
        # Select teacher login type and reload app to show teacher views
        if st.button('Teacher Portal :material/arrow_outward:', type='primary'):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    footer_home()
       
