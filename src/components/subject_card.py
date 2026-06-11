import streamlit as st

def subject_card(name, code, section, stats, footer_callback):
    with st.container(border=True):
        st.subheader(name)
        st.write(f"**Code:** {code} | **Section:** {section}")
        
        # Stats columns
        cols = st.columns(len(stats))
        for col, (icon, label, val) in zip(cols, stats):
            with col:
                st.markdown(f"### {icon} {val}")
                st.caption(label)
        
        # Footer callback (which is the share button function)
        if footer_callback:
            footer_callback()
