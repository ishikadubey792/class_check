from src.database.config import supabase
import streamlit as st 
import time
from src.database.db import enroll_student_to_subject

@st.dialog("Enroll in subject")
def enroll_dialog():
    """
    Renders a Streamlit dialog modal allowing students to enroll in a subject.
    Accepts a subject code, verifies it, checks if the student is already enrolled,
    and performs the database insert on confirmation.
    """
    st.write("Enter the subject code provided by your teacher to enroll")
    join_code = st.text_input("Subject Code", placeholder="Eg. CS101")
    
    # Handle enrollment submission
    if st.button("Enroll Now", type="primary", width='stretch'):
        if join_code:
            # Look up the subject details in database by the provided code
            response = supabase.table("subjects").select('subject_id,name,section').eq('subject_code', join_code).execute()
            if response.data:
                subject_data = response.data[0]
                student_id = st.session_state.student_data['student_id']
                
                # Check if student is already mapped to this subject
                check = supabase.table("subject_students").select('*').eq('subject_id', subject_data['subject_id']).eq('student_id', student_id).execute()
                if check.data:
                    st.warning("You are already enrolled in this subject!")
                else:
                    # Insert the new subject-student relationship
                    enroll_student_to_subject(student_id, subject_data['subject_id'])
                    st.success("Successfully Enrolled")
                    time.sleep(1)
                    st.rerun()
            else:
                st.warning("Subject not found!")
        else:
            st.warning("Please enter the subject code")

        