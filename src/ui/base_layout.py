
import streamlit as st

def style_background_home():
    st.markdown("""
    <style>
        .stApp {
            background: #5865F2 !important;
        }

        .stApp div[data-testid="stColumn"] {
            background-color: #E0E3FF !important;
            padding: 2.5rem !important;
            border-radius: 4rem !important;
            display: flex !important;
            flex-direction: column !important;
            align-items: center !important;
            justify-content: center !important;
            text-align: center !important;
        }

        .stApp div[data-testid="stColumn"] h2 {
            color: #1a1a1a !important;
            margin-bottom: 1.5rem !important;
        }
    </style>
    """, unsafe_allow_html=True)


def style_background_dashboard():
    st.markdown("""
    <style>
        .stApp {
            background-color: #E0E3FF !important;
        }

        .stApp div[data-testid="stColumn"]{
            background-color: #E0E3FF !important;
            padding: 2.5rem !important;
            border-radius: 5rem !important;
        }
    </style>
    """, unsafe_allow_html=True)


def style_base_layout():
    st.markdown("""
    <style>

        /* Google Fonts Import */
        @import url('https://fonts.googleapis.com/css2?family=Chelsea+Market&family=Outfit:wght@100..900&family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');

        /* Hide Streamlit UI */
        #MainMenu, header, footer {
            visibility: hidden;
        }

        /* Prevent fading / blurring during rerun loading */
        div[data-testid="stAppViewBlockContainer"], .element-container {
            opacity: 1 !important;
            filter: none !important;
            transition: none !important;
        }

        .block-container{
            padding-top: 1.5rem !important;
        }

        h1{
            font-family: 'Chelsea Market', cursive !important;
            font-size: 2rem !important;
            line-height: 1.1 !important;
            margin-bottom: 0rem !important;
            letter-spacing: 1px !important;
        }

        h2{
            font-family: 'Chelsea Market', cursive !important;
            font-size: 2rem !important;
            line-height: 1.1 !important;
            margin-bottom: 0rem !important;
            letter-spacing: 1px !important;
        }

        h3, h4, p{
            font-family: 'Outfit', sans-serif !important;
        }

        button{
            border-radius: 1.5em !important;
            background-color: #5865F2 !important;
            color: white !important;
            border: none !important;
            padding: 10px 24px !important;
            transition: transform 0.25s ease-in-out !important;
            display: inline-flex !important;
            flex-direction: row-reverse !important;
            align-items: center !important;
            gap: 8px !important;
        }

        button[kind="secondary"]{
            border-radius: 1.5em !important;
            background-color: #EB459E !important;
            color: white !important;
            border: none !important;
            padding: 10px 24px !important;
            transition: transform 0.25s ease-in-out !important;
            display: inline-flex !important;
            flex-direction: row-reverse !important;
            align-items: center !important;
            gap: 8px !important;
        }

        button[kind="tertiary"]{
            border-radius: 1.5em !important;
            background-color: black !important;
            color: white !important;
            border: none !important;
            padding: 10px 24px !important;
            transition: transform 0.25s ease-in-out !important;
            display: inline-flex !important;
            flex-direction: row-reverse !important;
            align-items: center !important;
            gap: 8px !important;
        }

        button:hover{
            transform: scale(1.05);
        }

    </style>
    """, unsafe_allow_html=True)