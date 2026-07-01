import streamlit as st

def subject_card(name, code, section, stats, footer_callback):
    """
    Renders a styled course/subject card in the dashboard.
    Displays course metadata, a dynamic set of statistics columns (such as student count
    or class totals), and executes a customizable footer callback (e.g., share code or unenroll button).
    """
    with st.container(border=True):
        st.subheader(name)
        st.write(f"**Code:** {code} | **Section:** {section}")
        
        # Render dynamic stats columns based on input array list
        cols = st.columns(len(stats))
        for col, (icon, label, val) in zip(cols, stats):
            with col:
                st.markdown(f"### {icon} {val}")
                st.caption(label)
        
        # Trigger custom footer action if callback function is defined
        if footer_callback:
            footer_callback()
