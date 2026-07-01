# Import configuration and pipelines
from src.database.config import supabase
from src.pipelines.face_pipeline import predict_attandance
import streamlit as st

# Import common UI dashboard components
from src.components.footer import footer_dashboard
from src.ui.base_layout import style_background_dashboard , style_base_layout
from src.components.header import header_dashboard

# Import database utilities for teacher and attendance actions
from src.database.db import check_teacher_exists, create_teacher, teacher_login,get_teacher_subjects, get_attendance_for_teacher

# Import dialogs and card components used in the dashboard
from src.components.dialogue_create_subject import create_subject_dialogue
from src.components.dialog_share_subject import share_subject_dialogue
from src.components.subject_card import subject_card
from src.components.add_photos_dialog import add_photos_dialog
from src.components.attendance_result_dialog import attendance_result_dialog
from src.components.voice_attendance_dialog import voice_attendance_dialog

import numpy as np 
from datetime import datetime
import pandas as pd 

@st.dialog("Share Subject Code")
def share_sub_dialogue(name, subject_code):
    """
    Renders a Streamlit dialog component displaying the unique join code for a subject.
    Students can use this code to enroll themselves in the course.
    """
    st.write(f"Share this code with your students to let them join the class **{name}**.")
    st.code(subject_code, language="text")

def teacher_screen():
    """
    Main entry point for the Teacher Screen. Manages layout, background styling,
    and routing between dashboard tabs, login, and registration forms.
    """
    # Apply custom dashboard styles and page layout configuration
    style_background_dashboard()
    style_base_layout()

    def teacher_dashboard():
        """
        Renders the logged-in teacher's dashboard, displaying welcome message,
        logout options, tab selectors, and the active tab content.
        """
        teacher_data = st.session_state.teacher_data
        c1, c2 = st.columns(2, vertical_alignment='center', gap='xlarge')

        with c1:
            header_dashboard()
        with c2:
            st.subheader(f"Welcome {teacher_data['name']}!")
            # Handle Logout: Reset login status and clear teacher data from session state
            if st.button("Logout", type='secondary', key='back_to_home'):
                st.session_state['is_logged_in'] = False
                del st.session_state.teacher_data
                st.rerun()

        st.space()

        # Initialize tab state if not already set (Default: Take Attendance)
        if 'current_teacher_tab' not in st.session_state:
            st.session_state.current_teacher_tab = 'take_attandance'

        # Tab Navigation Layout
        tab1, tab2, tab3 = st.columns(3)

        with tab1:
            type1 = "primary" if st.session_state.current_teacher_tab == 'take_attandance' else "tertiary"
            if st.button('Take Attandance', width='stretch', icon=':material/ar_on_you:', type=type1):
                st.session_state.current_teacher_tab = 'take_attandance'
                st.rerun()

        with tab2:
            type2 = "primary" if st.session_state.current_teacher_tab == 'manage_subjects' else "tertiary"
            if st.button('Manage Subjects', width='stretch', icon=':material/book_ribbon:', type=type2):
                st.session_state.current_teacher_tab = 'manage_subjects'
                st.rerun()

        with tab3:
            type3 = "primary" if st.session_state.current_teacher_tab == 'attandance_records' else "tertiary"
            if st.button('Attandance Records', width='stretch', icon=':material/cards_stack:', type=type3):
                st.session_state.current_teacher_tab = 'attandance_records'
                st.rerun()        
    
        st.divider()

        # Render active tab view based on selection state
        if st.session_state.current_teacher_tab == 'take_attandance':
            teacher_tab_take_attendance()
        elif st.session_state.current_teacher_tab == 'manage_subjects':
            teacher_tab_manage_subjects()
        elif st.session_state.current_teacher_tab == 'attandance_records':
            teacher_tab_attandance_records()
        
        footer_dashboard()

    def teacher_tab_take_attendance():
        """
        Renders the Take Attendance workspace, enabling the teacher to:
        1. Select a subject.
        2. Upload or snap one or more classroom photos.
        3. Trigger automated AI face recognition scanning.
        4. Or alternatively use Voice-based attendance tracking.
        """
        teacher_id = st.session_state.teacher_data['teacher_id']
        st.subheader("Take Attandance")

        # Initialize the list to store uploaded attendance images
        if 'attendance_images' not in st.session_state:
            st.session_state.attendance_images = []

        # Retrieve subjects taught by the teacher
        subjects = get_teacher_subjects(teacher_id)
        
        if not subjects:
            st.warning('You have not created any subjectsyet! Please create one to begin!')
            return 
        
        # Build mapping for selectbox: "Subject Name - Code" -> Subject ID
        subject_options = {f"{s['name']} - {s['subject_code']}" : s['subject_id'] for s in subjects}

        col1, col2 = st.columns([3, 1.5], vertical_alignment="bottom")

        with col1:
            selected_subject_label = st.selectbox(
                'Select Subject', 
                options=list(subject_options.keys())
            )
        
        with col2: 
            # Open file uploader/camera dialog for adding classroom photos
            if st.button('Add Photos', type='primary', icon=':material/photo_prints:', width='stretch'):
                add_photos_dialog()


        selected_subject_id = subject_options[selected_subject_label]

        st.divider()

        # Display thumbnail gallery of all currently uploaded classroom photos
        if st.session_state.attendance_images: 
            st.header('Added Photos')
            gallery_cols = st.columns(4)

            for idx,img in enumerate(st.session_state.attendance_images):
                with gallery_cols[idx % 4]:
                    st.image(img,width='stretch',caption=f'Photo {idx+1}')
            
        c1,c2,c3 = st.columns(3)

        with c1: 
            # Button to clear session's loaded photos
            if st.button('Clear all photos', width='stretch',type='tertiary', icon=':material/delete:', disabled=not st.session_state.attendance_images):
                st.session_state.attendance_images = []
                st.rerun()
            
        with c2:
            # Trigger Face Analysis Pipeline on the added photos
            has_photos = bool(st.session_state.attendance_images)
            if st.button('Run Analyze Faces', width='stretch',type='secondary', icon=':material/analytics:', disabled=not has_photos):
                with st.spinner('Deep Scanning Classroom Photos....'):
                    all_detected_id = {}

                    # Run prediction pipeline on each photo
                    for idx,img in enumerate(st.session_state.attendance_images):
                        # Convert PIL Image to numpy RGB representation
                        img_np = np.array(img.convert('RGB'))

                        # Detect and predict student identities in current photo
                        detected, _, _ = predict_attandance(img_np)

                        if detected:
                            # Map student ID to the photo index they were spotted in
                            for sid in detected.keys():
                                student_id = int(sid)

                                all_detected_id.setdefault(student_id, []).append(f"Photo {idx+1}")

                    
                    # Fetch all students officially enrolled in this subject
                    enrolled_res = supabase.table('subject_students').select("*,students(*)").eq('subject_id',selected_subject_id).execute()
                    enrolled_students = enrolled_res.data

                    if not enrolled_students:
                        st.warning("No students are enrolled in this subject!")
                    else:
                        results, attendance_to_log = [], []

                        current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S") 

                        # Cross-reference recognized student IDs with enrolled roster
                        for node in enrolled_students:
                            student = node['students']
                            sources = all_detected_id.get(int(student['student_id']), [])
                            is_present = len(sources) > 0

                            # Populate tabular visualization data
                            results.append({
                                'name' : student['name'],
                                'student_id': student['student_id'],
                                'Source' : ",".join(sources) if is_present else "--",
                                "status" : "✅ Present" if is_present else "❌ Absent",
                            })    

                            # Prepare records list for Supabase DB log
                            attendance_to_log.append({
                                'student_id': student['student_id'],
                                'subject_id': selected_subject_id,
                                'attendance_type': 'Present',
                                'timestamp': current_timestamp,
                                'is_present' : bool(is_present),
                                'source_images': sources
                            })
                        
                        # Display results table
                        df_results = pd.DataFrame(results)
                        attendance_result_dialog(df_results, attendance_to_log)
        with c3:
            # Fallback to voice command / microphone recognition mode
            if st.button("Use voice attendance", type='primary', icon=':material/mic:', width='stretch') : 
                voice_attendance_dialog(selected_subject_id)

    def teacher_tab_manage_subjects():
        """
        Renders the subjects management panel. Allows creation of new subjects
        and lists existing subjects along with student/class statistics and share codes.
        """
        teacher_id = st.session_state.teacher_data['teacher_id']
        col1,col2 = st.columns(2) 
        with col1:
            st.subheader("Manage Subjects", width='stretch')  
        
        with col2: 
            # Dialogue box to register a new subject code and metadata
            if st.button('Create New Subject', width='content'):
                create_subject_dialogue(teacher_id)

        # LIST ALL SUBJECTS 
        # Fetch and render all subjects associated with the logged-in teacher
        subjects = get_teacher_subjects(teacher_id)
        if subjects:
            for sub in subjects:
                stats = [
                    ("🧑‍🤝‍🧑", "Students", sub['total_students']),
                    ("⏰", "Classes", sub['total_classes']),
                ]
                
                # Capture current sub using default argument to avoid late-binding closure bugs
                def share_button(sub_item=sub):
                    if st.button(f"Share code: {sub_item['name']}", key=f"share_{sub_item['subject_code']}", icon=":material/share:"):
                        share_subject_dialogue(sub_item['name'], sub_item['subject_code'])
                    st.space()

                # Render subject details card UI
                subject_card(
                    name = sub['name'],
                    code = sub['subject_code'],
                    section = sub['section'],
                    stats = stats,
                    footer_callback = share_button
                )
        
        else:
            st.info("No subjects found. Create one above.")



       
    def teacher_tab_attandance_records():
        """
        Retrieves historical attendance records from database and displays them in
        an aggregated overview table, showing time, subject, and student presence count.
        """
        st.subheader("Attandance Records") 

        teacher_id = st.session_state.teacher_data['teacher_id'] 

        # Fetch attendance list for teacher's subjects
        records = get_attendance_for_teacher(teacher_id)

        if not records:
            return 
        
        data = []

        # Parse individual raw student attendance rows
        for r in records:
            ts = r.get('timestamp')

            data.append({
                "ts_group": ts.split(".")[0] if ts else None,
                "Time": datetime.fromisoformat(ts).strftime("%Y-%m-%d %I:%M %p") if ts else None,
                "Subject": r['subjects']['name'],
                "Subject Code": r['subjects']['subject_code'],
                "is_present": bool(r.get('is_present',False))
            })

        # Load records into Pandas DataFrame for easy aggregation
        df = pd.DataFrame(data)

        # Aggregate attendance rows by class session timestamp and subject to get total counts
        summary = (
            df.groupby(['ts_group', 'Time', 'Subject', 'Subject Code'])
            .agg(
                Present_count = ('is_present' , 'sum'),
                Total_count = ('is_present','count') 
            )
            .reset_index()
        )

        # Format stats for displaying in table: e.g., "✅ 15/20 Students"
        summary['Attendance Stats'] = (
            "✅ " + summary['Present_count'].astype(str) + "/" + 
            summary['Total_count'].astype(str) + " Students"
        )
        display_df = (summary.sort_values(by='ts_group',ascending=False)
                        [['Time','Subject','Subject Code','Attendance Stats']])

        # Render styled Streamlit dataframe
        st.dataframe(
            display_df,
            width='stretch',
            hide_index=True,
        )


    def login_teacher(username,password):    
        """
        Verifies credentials and updates the streamlit session state if authentication is successful.
        """
        if not username or not password:
            return False, "All fields are required"
        teacher = teacher_login(username,password)
        
        if teacher:
           st.session_state.user_role = 'teacher'
           st.session_state.teacher_data = teacher
           st.session_state.is_logged_in = True
           return True
        
        return False      
    def teacher_screen_login():
        """
        Renders the login UI view for teachers, requesting username and password.
        """
        c1,c2 = st.columns(2, vertical_alignment='center', gap='xlarge')

        with c1:
            header_dashboard()
        with c2:
            if st.button("Go Back to Home", type='secondary', key='back_to_home_login'):
                st.session_state['login_type'] = 'None'
                st.rerun()
            
        st.markdown("<h2 style='text-align: center;'>Login using Password</h2>", unsafe_allow_html=True)

        st.space()
        st.space()
        
        teacher_username = st.text_input("Enter Username", placeholder="Username", key="teacher_username_login")
        teacher_password = st.text_input("Enter Password", placeholder="Password", type="password", key="teacher_password_login")

        st.divider()

        btn1,btn2 = st.columns(2)
        with btn1:
            # Authenticate when Login is clicked
            if st.button("Login", key="loginbtn_login", icon=":material/login:"):
                if login_teacher(teacher_username,teacher_password):
                    st.toast("Welcome Back!", icon=":material/check:")
                    import time
                    time.sleep(2)
                    st.rerun() 
                else:
                    st.toast("Invalid Credentials!!", icon=":material/error:")    

        with btn2:
            # Navigate to teacher registration view
            if st.button("Register", type="primary", key="registerbtn_login", icon=":material/person_add:"):
                st.session_state.teacher_login_type = "register"
                st.rerun()    

        footer_dashboard()

    def register_teacher(teacher_username, teacher_name, teacher_password, teacher_password_confirm):
        """
        Validates the registration form inputs and registers the new teacher in the database.
        """
        if not teacher_username or not teacher_name or not teacher_password:
            return False, "All fields are required!"

        # Ensure username does not conflict with existing teachers
        if check_teacher_exists(teacher_username):
            return False, "Username already exists!"    
        
        # Verify passwords match
        if teacher_password != teacher_password_confirm:
            return False, "Passwords do not match"

        try: 
            create_teacher(teacher_username, teacher_name, teacher_password)
            return True, "Registration successful!"  
        except Exception as e:
            print(f"Registration error: {e}")
            return False, "Unexpected Error...Try again!"

    def teacher_screen_register():
        """
        Renders the registration form layout for new teacher accounts.
        """
        c1, c2 = st.columns(2, vertical_alignment='center', gap='xxlarge')

        with c1:
            header_dashboard()
        with c2:
            if st.button("Go Back to Home", type='secondary', key='back_to_home_register'):
                st.session_state['login_type'] = 'None'
                st.rerun()
            
        st.header("Register your Teacher profile...")

        st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)
        
        teacher_username = st.text_input("Enter Username", placeholder="Username", key="teacher_username_register")
        teacher_name = st.text_input("Enter Name", placeholder="Name", key="teacher_name_register")
        teacher_password = st.text_input("Enter Password", placeholder="Password", type="password", key="teacher_password_register")
        teacher_password_confirm = st.text_input("Confirm Password", placeholder="Confirm Password", type="password", key="teacher_password_confirm_register")

        st.divider()

        btn1, btn2 = st.columns(2)
        with btn1:
            # Process registration on button click
            if st.button("Register", type="primary", key="registerbtn_register", icon=":material/person_add:"): 
                success, message = register_teacher(teacher_username, teacher_name, teacher_password, teacher_password_confirm)

                if success: 
                    st.success(message)
                    import time
                    time.sleep(2)
                    st.session_state.teacher_login_type = "login"
                    st.rerun() 
                else:
                    st.error(message)         

        with btn2:
            # Switch view mode to login if already registered
            if st.button("Login", key="loginbtn_register", icon=":material/login:"):
                st.session_state.teacher_login_type = "login"
            
        footer_dashboard()

    # Render appropriate screen based on state
    # If teacher_data is populated, user is authenticated: show the dashboard
    if "teacher_data" in st.session_state:
        teacher_dashboard()
    # Otherwise, show either login or register flow based on state
    else:
        if "teacher_login_type" not in st.session_state:
            st.session_state.teacher_login_type = "login"

        if st.session_state.teacher_login_type == "login":
            teacher_screen_login()
        elif st.session_state.teacher_login_type == "register":
            teacher_screen_register()