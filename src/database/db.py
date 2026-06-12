import bcrypt
from src.database.config import supabase
import streamlit as st


def hash_pass(password):
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

def check_pass(pwd, hashed):
    return bcrypt.checkpw(pwd.encode(), hashed.encode())    


def check_teacher_exists(username):
    # check for unique username, returns false when username already exists 
    response = supabase.table("teachers").select("username").eq("username", username).execute()
    return len(response.data) > 0


def create_teacher(username, name, password):
    data = {"username": username, "password": hash_pass(password),"name": name}
    response = supabase.table("teachers").insert(data).execute()
    return response.data


def teacher_login(username,password):
    response = supabase.table("teachers").select("*").eq("username", username).execute()
    
    if response.data:
        teacher = response.data[0]
        if check_pass(password,teacher['password']):
            return teacher    
    return None

@st.cache_data(ttl=300)
def get_all_students():
    response = supabase.table("students").select("*").execute()
    return response.data   

def create_student(new_name,face_embedding,voice_embedding=None):
    data = {
        'name' : new_name,
        'face_embedding' : face_embedding,
        'voice_embedding' : voice_embedding
    }

    response = supabase.table("students").insert(data).execute()
    st.cache_data.clear()
    return response.data

def create_subject(subject_code,name,section,teacher_id):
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
    response = supabase.table("subjects").select("subject_id").eq("subject_id", sub_id).execute()
    return len(response.data) > 0

@st.cache_data(ttl=300)
def get_teacher_subjects(teacher_id):
    response = supabase.table("subjects").select("*, subject_students(count),attendance_logs(timestamp)").eq("teacher_id", teacher_id).execute()
    subjects = response.data
    
    # Try fetching total_students and total_classes from respective tables if they exist
    for sub in subjects:
        # total students from relation query count
        if 'subject_students' in sub and sub['subject_students']:
            sub['total_students'] = sub['subject_students'][0].get('count', 0)
        else:
            sub['total_students'] = 0
            
        # total classes from unique timestamps in attendance_logs
        if 'attendance_logs' in sub and sub['attendance_logs']:
            unique_timestamps = set(log.get('timestamp') for log in sub['attendance_logs'] if log.get('timestamp'))
            sub['total_classes'] = len(unique_timestamps)
        else:
            sub['total_classes'] = 0
            
    return subjects


def enroll_student_to_subject(student_id,subject_id):
    data = {
        'student_id' : student_id,
        'subject_id' : subject_id
    }

    response = supabase.table("subject_students").insert(data).execute()
    st.cache_data.clear()
    return response.data

def unenroll_student_to_subject(student_id,subject_id):
    response = supabase.table("subject_students").delete().eq('student_id',student_id).eq('subject_id',subject_id).execute()
    st.cache_data.clear()
    return response.data

@st.cache_data(ttl=300)
def get_student_subjects(student_id):
    response = supabase.table("subject_students").select("*,subjects(*, teachers(*))").eq("student_id", student_id).execute()
    return response.data

@st.cache_data(ttl=300)
def get_student_attendance(student_id):
    response = supabase.table("attendance_logs").select("*,subjects(*)").eq("student_id", student_id).execute()
    return response.data


def create_attendance(logs):
    response = supabase.table("attendance_logs").insert(logs).execute()
    st.cache_data.clear()
    return response.data

@st.cache_data(ttl=300)
def get_attendance_for_teacher(teacher_id):
    response = supabase.table("attendance_logs").select("*,subjects!inner(*)").eq("subjects.teacher_id", teacher_id).execute()
    return response.data    