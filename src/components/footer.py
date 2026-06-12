import streamlit as st

def footer_home():
    st.markdown(f""" 
        <!-- Google Fonts Import for Plus Jakarta Sans -->
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
        </style>

        <div style="margin-top: 3.5rem; text-align: center; font-family: 'Plus Jakarta Sans', sans-serif;">
             <p style="color: #FFFFFF; font-weight: 700; font-size: 0.95rem; margin: 0; letter-spacing: 1px;">
                 SNAPCLASS <span style="font-weight: 300; opacity: 0.4; margin: 0 8px;">|</span> <span style="font-weight: 400; opacity: 0.9; letter-spacing: 0.5px;">Multimodal Face & Voice Attendance</span>
             </p>
             <p style="color: #E0E3FF; font-size: 0.75rem; font-weight: 500; margin: 6px 0 0 0; opacity: 0.6; letter-spacing: 0.8px;">
                 © 2026 SNAPCLASS. ALL RIGHTS RESERVED.
             </p>
        </div>
    """, unsafe_allow_html=True)    


def footer_dashboard():
    st.markdown(f""" 
        <!-- Google Fonts Import for Plus Jakarta Sans -->
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
        </style>

        <div style="margin-top: 3.5rem; text-align: center; font-family: 'Plus Jakarta Sans', sans-serif;">
             <p style="color: #5865F2; font-weight: 700; font-size: 0.95rem; margin: 0; letter-spacing: 1px;">
                 SNAPCLASS <span style="font-weight: 300; color: #718096; opacity: 0.4; margin: 0 8px;">|</span> <span style="color: #2C3E50; font-weight: 400; letter-spacing: 0.5px;">Multimodal Face & Voice Attendance</span>
             </p>
             <p style="color: #718096; font-size: 0.75rem; font-weight: 500; margin: 6px 0 0 0; letter-spacing: 0.8px;">
                 © 2026 SNAPCLASS. ALL RIGHTS RESERVED.
             </p>
        </div>
    """, unsafe_allow_html=True)    
