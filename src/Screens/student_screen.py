# Import PIL and Streamlit utilities
from PIL.Image import enum
from PIL import Image
import streamlit as st
import numpy as np
import time

# Import common UI styling and page layouts
from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.components.header import header_dashboard
from src.components.footer import footer_dashboard

# Import custom visual components
from src.components.enroll_dialog import enroll_dialog
from src.components.subject_card import subject_card

# Import image and voice model processing pipelines
from src.pipelines.face_pipeline import predict_attandance, get_face_embeddings, train_classifier
from src.pipelines.voice_pipeline import get_voice_embedding

# Import database CRUD interfaces for student management
from src.database.db import get_all_students, create_student, get_student_subjects, get_student_attendance, unenroll_student_to_subject

def student_dashboard():
    """
    Renders the dashboard for logged-in students.
    Displays:
    - Welcome header and logout triggers.
    - An option to enroll in new subjects via standard dialog.
    - Grid listing the student's enrolled subjects, status metrics (Total classes vs. Attended), 
      and an unenrollment trigger callback.
    """
    student_data = st.session_state.student_data
    student_id = student_data['student_id']
    c1,c2 = st.columns(2, vertical_alignment='center', gap='xlarge')

    with c1:
        header_dashboard()
    with c2:
        st.subheader(f"Welcome {student_data['name']}!")
        # Clear student session logs to handle logout
        if st.button("Logout", type='secondary', key='back_to_home'):
            st.session_state['is_logged_in'] = False
            del st.session_state.student_data
            st.rerun()

    st.space() 

    c1,c2 = st.columns(2)

    with c1: 
        st.header("Your enrolled subjects")
    with c2:
        # Launch modal to join a subject via subject code
        if st.button('Enroll in subject',type='primary', width='stretch'):
            enroll_dialog()
        

    st.divider()

    # Load enrolled courses and historic attendance data from database
    with st.spinner('Loading your enrolled subjects..'):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)
         
    stats_map = {}

    # Aggregate attendance logs to compute present vs. total classes for each course
    for log in logs:
        sub_id = log['subject_id']
        if sub_id not in stats_map:
            stats_map[sub_id] = {"total":0, "attended":0}
            
        stats_map[sub_id]['total'] += 1

        if log.get('is_present'):
            stats_map[sub_id]['attended'] += 1
        
    # Render enrolled courses in a 2-column grid
    cols = st.columns(2)
    for i, sub_node in enumerate(subjects):
        sub = sub_node['subjects']
        sub_id = sub['subject_id']

        stats = stats_map.get(sub_id,{"total":0, "attended":0})

        def unenroll_button():
            # Button callback to unenroll student from the current subject
            if st.button("Unenroll from the course", type='tertiary',icon=":material/delete_forever:"):
                unenroll_student_to_subject(student_id, sub_id)
                st.rerun()

        with cols[i % 2]:
            subject_card(
                name = sub['name'],
                section = sub['section'],
                code = sub['subject_code'],
                stats = [
                    ('📅', 'Total', stats['total']),
                    ('✅', 'Attended', stats['attended'])
                ],
                footer_callback= unenroll_button
            )
        
        

    


    footer_dashboard() 
        
def student_screen():
    """
    Handles rendering for the overall Student view.
    If authenticated, launches the student_dashboard.
    If unauthenticated, prompts the user to perform biometric FaceID login via Streamlit camera component,
    and falls back to registration if the face is not recognized in the system database.
    """
    style_background_dashboard()
    style_base_layout()

    # Route straight to dashboard if student profile session data is already loaded
    if "student_data" in st.session_state:
        student_dashboard()
        return
    
    
    c1,c2 = st.columns(2, vertical_alignment='center', gap='xlarge')

    with c1:
        header_dashboard()
    with c2:
        if st.button("Go Back to Home", type='secondary', key='back_to_home_login'):
            st.session_state['login_type'] = 'None'
            st.rerun()
            
    st.markdown("<h2 style='text-align: center;'>Login using FaceID.</h2>", unsafe_allow_html=True)

    st.space()
    st.space()

    show_registration = False
    # Streamlit camera widget to capture user's face for validation
    photo_source = st.camera_input("Position your face in the center.")

    if photo_source:
        # Load the captured photo into a numpy representation
        img = np.array(Image.open(photo_source))

        with st.spinner('AI is scanning...'):
            # Invoke facial verification pipeline
            detected,all_ids,num_faces = predict_attandance(img)

            if num_faces == 0:
                st.warning('Face not found!')
            elif num_faces > 1:
                st.warning('Multiple faces found.')
            else:
                student = None
                # Match recognized face ID against student records
                if detected:
                    student_id = list(detected.keys())[0]
                    all_students = get_all_students()
                    student = next((s for s in all_students if s['student_id'] == student_id), None)
                
                # If matched, set logged in states and refresh dashboard
                if student:
                    st.session_state.is_logged_in = True
                    st.session_state.user_role = 'student'
                    st.session_state.student_data = student
                    st.success(f"Student Verified. Welcome {student['name']}!")
                    time.sleep(1)
                    st.rerun()
                else:
                    # If facial embedding has no matches, display the registration container
                    st.info('Face not recognized! You might be a new student!')
                    show_registration = True 

    # Show registration panel if new student biometrics are captured
    if show_registration:
        with st.container(border=True):
            st.header('Register New Profile.')
            new_name = st.text_input('Enter your name',key='student_reg_name', placeholder="Your Name Here...")
            
            st.subheader('Optional: Voice Enrollment')
            st.info("Enroll your voice for voice only attandance.")
            
            audio_data = None

            try: 
                # Request microphonic input from student for voice fingerprinting
                audio_data = st.audio_input('Record a short phrase like I am present, my name is disha.')
            except Exception:
                st.error('Audio Data failed.')

            if st.button('Create Account', type='primary'):
                if new_name:
                    with st.spinner('Creating Profile...'):
                        img = np.array(Image.open(photo_source))
                        # Generate the facial embedding feature array
                        encodings = get_face_embeddings(img)
                        if encodings:
                            face_emb = encodings[0].tolist()

                            voice_emb = None
                            if audio_data:
                                # Fetch voice embedding from voice fingerprint model
                                voice_emb = get_voice_embedding(audio_data.read())

                            # Insert student metadata & biometrics into Supabase DB
                            response_data = create_student(new_name, face_embedding=face_emb, voice_embedding=voice_emb)

                            if response_data:
                                # Retrain recognition classifier with the new student's embeddings
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = 'student'
                                st.session_state.student_data = response_data[0]
                                st.success(f'Profile Created. Welcome {new_name}!')
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error("Database insert failed. Please try again.")
                        else:
                            st.error("No face detected in the photo. Please position your face clearly in the camera.")

                else:
                    st.error("Please Enter Your Name!")



    footer_dashboard()    