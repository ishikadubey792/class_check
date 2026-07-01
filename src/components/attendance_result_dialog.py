import streamlit as st 
from src.database.db import create_attendance

def show_attendance_result(df, logs):
    """
    Renders the review screen for attendance logs inside the dialog.
    Displays a dataframe table of students and provides actions to:
    - Discard results (clearing temporary session image/voice structures).
    - Confirm and Save results to the database via database utilities.
    """
    st.write("Please review attendance before comfirming.")
    st.dataframe(df, use_container_width='stretch', hide_index=True)

    col1, col2 = st.columns(2)

    with col1: 
        # Action to discard current session attendance run
        if st.button("Discard", width='stretch'):
            st.session_state.voice_attendance_results = None
            st.session_state.attendance_images = []
            st.rerun()
    
    with col2: 
        # Action to confirm data and save it in Supabase DB
        if st.button("Confirm & Save", type='primary', width='stretch'):
            try: 
                create_attendance(logs)
                st.toast("Attendance Taken Successfully.")
                # Reset temporary photo and voice cache variables
                st.session_state.attendance_images = []
                st.session_state.voice_attendance_results = None
                st.rerun()
            except Exception:
                st.error("Failed to save attendance!")

@st.dialog("Attendance Report")
def attendance_result_dialog(df, logs):
    """
    Renders the overall Attendance Report dialog container.
    """
    show_attendance_result(df, logs)
    