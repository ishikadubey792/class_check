import streamlit as st 
from src.database.db import create_attendance

def show_attendance_result(df,logs):
    
        st.write("Please review attendance before comfirming.")
        st.dataframe(df, use_container_width='stretch', hide_index=True)

        
        col1, col2 = st.columns(2)

        with col1: 
            if st.button("Discard", width='stretch'):
                st.session_state.voice_attendance_results = None
                st.session_state.attendance_images = []
                st.rerun()
        
        with col2: 
            if st.button("Confirm & Save", type='primary', width='stretch'):
                try: 
                    create_attendance(logs)
                    st.toast("Attendance Taken Successfully.")
                    st.session_state.attendance_images = []
                    st.session_state.voice_attendance_results = None
                    st.rerun()
                except:
                    st.error("Failed to save attendance!")

@st.dialog("Attendance Report")
def attendance_result_dialog(df,logs):
    show_attendance_result(df,logs)
    