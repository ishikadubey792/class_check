from src.database.db import enroll_student_to_subject
import streamlit as st 
from src.database.config import supabase
import time 

@st.dialog('Quick Enrollment')
def auto_enroll_dialog(subject_code):
    """
    Renders a Streamlit dialog modal to handle quick enrollment of a student 
    into a class using a subject code (e.g., triggered from a deep link URL parameter).
    """
    st.toast(f"Checking class invitation: {subject_code}...")
    student_id = st.session_state.student_data['student_id']
    
    # Query database to retrieve subject details by the unique subject code
    response = supabase.table('subjects').select('subject_id,name').eq('subject_code', subject_code).execute()

    # Case 1: Subject does not exist in the system database
    if not response.data:
        st.error('Subject not found')
        if st.button('Close'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
        return
    subject = response.data[0]

    # Case 2: Subject exists; verify if student is already enrolled
    check = supabase.table('subject_students').select('*').eq('subject_id', subject['subject_id']).eq('student_id', student_id).execute()
    if check.data:
        st.warning('You are already enrolled in this subject!')
        if st.button('Got it!'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
        return
    
    # Case 3: Subject exists and student is not enrolled yet; ask for confirmation
    st.markdown(f"Would you like to enroll in **{subject['name']}**?")

    col1, col2 = st.columns(2)

    with col1: 
        # User declines enrollment invitation
        if st.button('No Thanks'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
    with col2: 
        # User accepts enrollment invitation
        if st.button('Yes enroll now!', type='primary', width='stretch'):
            # Insert enrollment mapping record into database
            enroll_student_to_subject(student_id, subject['subject_id'])
            st.success('Welcome to the Class!', icon=':material/school:')
            time.sleep(2)
            # Clear URL query parameters and pending session state parameters to prevent loop
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
    