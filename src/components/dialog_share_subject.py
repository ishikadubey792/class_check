import streamlit as st
import segno
import io 

@st.dialog("Share Class Link")
def share_subject_dialogue(subject_name, subject_code):
    """
    Renders a Streamlit dialog modal allowing teachers to share a course joining link.
    It generates a deep-link URL containing the subject code, creates a QR code 
    representation using segno, and displays both for student scanning/copying.
    """
    app_domain = "classcheck-main.streamlit.app"
    # Format deep link URL with join_code query parameter
    join_url = f"{app_domain}?join_code={subject_code}"
    
    st.header("Scan to Join")

    # Generate QR Code mapping to the join URL
    qr = segno.make(join_url)

    # Save generated QR code as a PNG file bytes array
    out = io.BytesIO()
    qr.save(out, kind='png', scale=10, border=1)

    col1, col2 = st.columns(2)

    with col1: 
        st.markdown("### Copy Link")
        # Display clickable/copyable URL text block
        st.code(join_url, language="text")
        # Display raw subject join code
        st.code(subject_code, language="text")
        st.info('Copy this link to share on Whatsapp or Email.')

    with col2: 
        st.markdown("### Scan to Join")
        # Render QR code image from bytes stream
        st.image(out.getvalue(), caption='QR Code for class joining')