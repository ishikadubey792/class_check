import streamlit as st
from src.Screens.home_screen import home_screen
from src.Screens.teacher_screen import teacher_screen
from src.Screens.student_screen import student_screen
from src.components.auto_enroll_dialog import auto_enroll_dialog

def main():
    
    if 'login_type' not in st.session_state:
        st.session_state['login_type'] = 'None'
    
    match st.session_state['login_type']:
        case 'teacher':
            teacher_screen()
        case 'student':
            student_screen()
        case 'None':
            home_screen()
    
    # Capture join_code in session state to survive widget/rerun refreshes
    join_code = st.query_params.get('join_code') or st.query_params.get('join-code')
    st.write(f"DEBUG: query_params={dict(st.query_params)}, is_logged_in={st.session_state.get('is_logged_in')}, student_data={'student_data' in st.session_state}, pending_join_code={st.session_state.get('pending_join_code')}")
    if join_code:
        st.session_state.pending_join_code = join_code
        if st.session_state.get('login_type') != 'student':
            st.session_state.login_type = 'student'
            st.rerun()

    # Trigger popup if student is logged in and there is a pending join code
    pending_join_code = st.session_state.get('pending_join_code')
    if pending_join_code and st.session_state.get('is_logged_in') and 'student_data' in st.session_state:
        auto_enroll_dialog(pending_join_code)

main()    