import streamlit as st

def header_home():

    # logo_url = "logo.png"
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"
    st.markdown(f""" 

        <div style="display: flex; flex-direction: column; justify-content: center; align-items: center; margin-bottom: 30px;  margin-top: 30px">
            <img src="{logo_url}" style="height: 100px;"/>
            <h1 style="text-align: center; color: #E0E3FF">Snap<br/>Class</h1>
        </div>
        
    """, unsafe_allow_html=True)    


def header_dashboard():

    # logo_url = "logo.png"
    logo_url = "https://i.ibb.co/YTYGn5qV/logo.png"
    st.markdown(f""" 

        <div style="display: flex; justify-content: center; align-items: center; gap:10px">
            <img src="{logo_url}" style="height: 85px"/>
            <h2 style="text-align: left; color: #5865F2; margin:0; position:relative;top:15px">Snap<br/>Class</h2>
        </div>
        
    """, unsafe_allow_html=True)    
