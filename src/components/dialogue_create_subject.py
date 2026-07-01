import streamlit as st
from src.database.db import create_subject

@st.dialog("Create new subject")
def create_subject_dialogue(teacher_id):
    """
    Renders a Streamlit dialog modal allowing teachers to create a new subject.
    Takes the subject code, name, and section parameters, validates that they 
    are not empty, inserts them into the database, and re-renders the underlying dashboard.
    """
    st.write("Enter the details of new subject.")
    
    # Input fields for subject metadata
    sub_id = st.text_input("Subject Code", placeholder="e.g. CSE101")
    sub_name = st.text_input("Subject Name", placeholder="e.g. Introduction to Computer Science")
    sub_section = st.text_input("Subject Section", placeholder="e.g. A")

    # Handle form submission
    if st.button("Create Subject Now", type='primary', width='stretch'):
        # Validate that all inputs are filled
        if sub_id and sub_name and sub_section:
            try: 
                # Create the subject record in the database
                create_subject(sub_id, sub_name, sub_section, teacher_id)
                st.toast("Subject created successfully!", icon=":material/check:")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating subject! {e}", icon=":material/error:")    
        else:
            st.warning("Please fill all the fields!")