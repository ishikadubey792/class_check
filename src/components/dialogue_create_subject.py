import streamlit as st
from src.database.db import create_subject

@st.dialog("Create new subject")
def create_subject_dialogue(teacher_id):
    st.write("Enter the details of new subject.")
    sub_id = st.text_input("Subject Code", placeholder="e.g. CSE101")
    sub_name = st.text_input("Subject Name", placeholder="e.g. Introduction to Computer Science")
    sub_section = st.text_input("Subject Section", placeholder="e.g. A")


    if st.button("Create Subject Now", type='primary', width='stretch'):
        if sub_id and sub_name and sub_section:
            try: 
                create_subject(sub_id,sub_name,sub_section,teacher_id)
                st.toast("Subject created successfully!", icon=":material/check:")
                st.rerun()
            except Exception as e:
                st.error(f"Error creating subject! {e}", icon=":material/error:")    
        else:
            st.warning("Please fill all the fields!")