import streamlit as st
from src.pipelines.voice_pipeline import process_bulk_audio
from src.database.config import supabase
from datetime import datetime
import pandas as pd 
from src.components.attendance_result_dialog import show_attendance_result

@st.dialog('Voice Attendance')
def voice_attendance_dialog(selected_subject_id):
    """
    Renders a Streamlit dialog modal allowing teachers to take attendance using voice.
    Records classroom audio, retrieves enrolled students' voice embedding templates,
    processes speaker matching via voice pipeline, and renders the review results.
    """
    st.write(f'Voice Attendance for subject {selected_subject_id}')

    audio_data = None
    
    # Request microphone input from teacher to record classroom roll call
    audio_data = st.audio_input("Record Classrom audio")

    # Analyze audio trigger
    if st.button('Analyze Audio', width='stretch', type='primary'):
        if audio_data is None:
            st.warning("Please record classroom audio first!")
            return

        with st.spinner("Processing audio"):
            # Fetch all students enrolled in this subject from DB
            enrolled_res = supabase.table('subject_students').select("*,students(*)").eq('subject_id', selected_subject_id).execute()
            enrolled_students = enrolled_res.data

            if not enrolled_students:
                st.warning("No students are enrolled in this subject!")
                return
            
            # Map student ID to their registered voice fingerprint embedding template
            candidates_dict = {
                s['students']['student_id']: s['students']['voice_embedding']
                for s in enrolled_students if s['students'].get('voice_embedding')
            }

            if not candidates_dict:
                st.warning("No students have enrolled with voice embeddings yet")
                return 

            audio_bytes = audio_data.read()
            
            # Invoke speaker diarization/recognition bulk audio segmentation pipeline
            detected_scores = process_bulk_audio(audio_bytes, candidates_dict)
            
            results, attendance_to_log = [], []
            current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S") 

            # Cross-reference speaker scores with enrolled student roster
            for node in enrolled_students:
                student = node['students']
                score = detected_scores.get(student['student_id'], 0.0)
                is_present = bool(score > 0)

                # Populate UI dataframe row representation
                results.append({
                    'name' : student['name'],
                    'student_id': student['student_id'],
                    'score' : score if is_present else "--",
                    "status" : "✅ Present" if is_present else "❌ Absent",
                })

                # Prepare logs to insert into database
                attendance_to_log.append({
                    'student_id': student['student_id'],
                    'subject_id': selected_subject_id,
                    'timestamp': current_timestamp,
                    'is_present' : bool(is_present),
                })
            
            # Save results into session state and reload dialog to display summary
            st.session_state.voice_attendance_results = (pd.DataFrame(results), attendance_to_log)
            st.rerun()
    
    # If audio has been analyzed, display the review results and confirm button
    if st.session_state.get('voice_attendance_results'):
        st.divider()
        df_results, logs = st.session_state.voice_attendance_results          
        show_attendance_result(df_results, logs)