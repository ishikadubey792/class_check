import bcrypt
from src.database.config import supabase
import streamlit as st

def hash_pass(password):
    """
    Hashes a plaintext password using bcrypt with a randomly generated salt.
    Converts the output to a UTF-8 string for storage.
    """
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    """
    Checks if a plaintext password matches a stored bcrypt hash.
    """
    return bcrypt.checkpw(pwd.encode(), hashed.encode())    

def check_teacher_exists(username):
    """
    Checks the database to see if a teacher with the given username already exists.
    Returns True if exists, False otherwise.
    """
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0

def create_teacher(username, name, password):
    """
    Inserts a new teacher record into the database with a hashed password.
    """
    data = {"username": username, "password": hash_pass(password), "name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data

def teacher_login(username, password):
    """
    Validates teacher credentials. Retrieves user profile by username 
    and checks if the plaintext password matches the stored hash.
    """
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    
    if response.data:
        teacher = response.data[0]
        if check_pass(password, teacher['password']):
            return teacher    
    return None

@st.cache_data(ttl=300)
def get_all_students():
    """
    Retrieves all student profiles (including embeddings) from the database.
    Cached for 5 minutes (300 seconds) to limit database load.
    """
    response = supabase.table("students").select("*").execute()
    return response.data   

def create_student(new_name, face_embedding, voice_embedding=None):
    """
    Creates a new student profile in the database.
    Clears Streamlit's data cache so subsequent queries pull the new record.
    """
    data = {
        'name' : new_name,
        'face_embedding' : face_embedding,
        'voice_embedding' : voice_embedding
    }

    response = supabase.table("students").insert(data).execute()
    st.cache_data.clear()
    return response.data

def create_subject(subject_code, name, section, teacher_id):
    """
    Creates a new subject record.
    Clears Streamlit's data cache to keep courses dashboard updated.
    """
    data = {
        'subject_code' : subject_code,
        'name' : name,
        'section' : section,
        'teacher_id' : teacher_id
    }

    response = supabase.table("subjects").insert(data).execute()
    st.cache_data.clear()
    return response.data

def check_subject_exists(sub_id):
    """
    Checks if a subject with the given subject_id exists in the database.
    """
    response = supabase.table("subjects").select("subject_id").eq("subject_id", sub_id).execute()
    return len(response.data) > 0

@st.cache_data(ttl=300)
def get_teacher_subjects(teacher_id):
    """
    Retrieves all subjects managed by a specific teacher, aggregating the 
    total number of enrolled students and unique attendance classes.
    Cached for 5 minutes.
    """
    response = supabase.table("subjects").select("*, subject_students(count), attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data
    
    # Calculate stats (total students and classes) for each subject
    for sub in subjects:
        # Extract enrolled student count from count relationship
        if 'subject_students' in sub and sub['subject_students']:
            sub['total_students'] = sub['subject_students'][0].get('count', 0)
        else:
            sub['total_students'] = 0
            
        # Count classes based on unique timestamps present in attendance logs
        if 'attendance_logs' in sub and sub['attendance_logs']:
            unique_timestamps = set(log.get('timestamp') for log in sub['attendance_logs'] if log.get('timestamp'))
            sub['total_classes'] = len(unique_timestamps)
        else:
            sub['total_classes'] = 0
            
    return subjects

def enroll_student_to_subject(student_id, subject_id):
    """
    Enrolls a student to a specific subject in the database.
    Clears Streamlit data cache to refresh lists.
    """
    data = {
        'student_id' : student_id,
        'subject_id' : subject_id
    }

    response = supabase.table("subject_students").insert(data).execute()
    st.cache_data.clear()
    return response.data

def unenroll_student_to_subject(student_id, subject_id):
    """
    Deletes the subject-student mapping to unenroll a student.
    Clears Streamlit data cache to refresh lists.
    """
    response = supabase.table("subject_students").delete().eq('student_id', student_id).eq('subject_id', subject_id).execute()
    st.cache_data.clear()
    return response.data

@st.cache_data(ttl=300)
def get_student_subjects(student_id):
    """
    Retrieves all subjects a specific student is enrolled in, 
    joining subject details and corresponding teachers. Cached for 5 minutes.
    """
    response = supabase.table("subject_students").select("*, subjects(*, teachers(*))").eq("student_id", student_id).execute()
    return response.data

@st.cache_data(ttl=300)
def get_student_attendance(student_id):
    """
    Retrieves historical attendance logs for a specific student, 
    joining subject metadata. Cached for 5 minutes.
    """
    response = supabase.table("attendance_logs").select("*, subjects(*)").eq("student_id", student_id).execute()
    return response.data

def create_attendance(logs):
    """
    Inserts a batch of attendance log records (present/absent) into database.
    Clears Streamlit data cache to ensure historical records are up-to-date.
    """
    response = supabase.table("attendance_logs").insert(logs).execute()
    st.cache_data.clear()
    return response.data

@st.cache_data(ttl=300)
def get_attendance_for_teacher(teacher_id):
    """
    Retrieves attendance logs for all subjects managed by a specific teacher.
    Uses inner join to filter by teacher_id. Cached for 5 minutes.
    """
    response = supabase.table("attendance_logs").select("*, subjects!inner(*)").eq("subjects.teacher_id", teacher_id).execute()
    return response.data    