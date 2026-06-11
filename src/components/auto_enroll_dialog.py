from src.database.db import enroll_student_to_subject
import streamlit as st 
from src.database.config import supabase
import time 


@st.dialog('Quick Enrollment')
def auto_enroll_dialog(subject_code):
    st.toast(f"Checking class invitation: {subject_code}...")
    student_id = st.session_state.student_data['student_id']
    
    response = supabase.table('subjects').select('subject_id,name').eq('subject_code',subject_code).execute()

    if not response.data:
        st.error('Subject not found')
        if st.button('Close'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
        return
    subject = response.data[0]

    check = supabase.table('subject_students').select('*').eq('subject_id',subject['subject_id']).eq('student_id',student_id).execute()
    if check.data:
        st.warning('You are already enrolled in this subject!')
        if st.button('Got it!'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
        return
    
    st.markdown(f"Would you like to enroll in **{subject['name']}**?")

    col1, col2 = st.columns(2)

    with col1: 
        if st.button('No Thanks'):
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()
    with col2: 
        if st.button('Yes enroll now!', type='primary',width='stretch'):
            enroll_student_to_subject(student_id,subject['subject_id'])
            st.success('Welcome to the Class!', icon=':material/school:')
            time.sleep(2)
            st.query_params.clear()
            st.session_state.pop('pending_join_code', None)
            st.rerun()

            
        
    