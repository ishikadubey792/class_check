import dlib
import numpy as np 
import face_recognition_models
from sklearn.svm import SVC
import streamlit as st 
from src.database.db import get_all_students 

@st.cache_resource
def load_dlib_models():
    """
    Loads and caches key dlib face recognition models:
    - Frontal face detector.
    - 5/68-point shape predictor for face landmarks.
    - ResNet-based face recognition encoder model.
    """
    detector = dlib.get_frontal_face_detector()

    # Load 68-point landmark predictor
    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )

    # Load ResNet-based face representation model
    face_recog = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )
    return detector, sp, face_recog

def get_face_embeddings(image_np):
    """
    Given a numpy image representation, detects all faces and computes 
    their corresponding 128-dimensional facial embeddings.
    """
    detector, sp, face_recog = load_dlib_models()
    # Detect faces in the image using 1 upsampling level
    faces = detector(image_np, 1)
    
    encoding = []

    # Compute facial embeddings for each detected face bounding box
    for face in faces:
        # Detect facial landmarks
        shape = sp(image_np, face)
        # Compute 128-dimensional embedding vector
        face_descriptor = face_recog.compute_face_descriptor(image_np, shape, 1)
        encoding.append(np.array(face_descriptor))

    return encoding

@st.cache_resource
def get_trained_model():
    """
    Fetches all student face embeddings from the database, builds training dataset, 
    and trains a linear SVM classifier to identify students. Caches the resulting model.
    """
    X = []
    Y = [] 

    # Retrieve all student profiles
    student_db = get_all_students()

    if not student_db:
        return None

    # Aggregate student embeddings and map them to their corresponding student_ids
    for student in student_db: 
        embedding = student.get('face_embedding')
        if embedding:
            X.append(np.array(embedding))
            Y.append(student.get('student_id'))
    
    if len(X) == 0:
        return None
    
    # Initialize Support Vector Machine (SVM) Classifier
    clf = SVC(C=1, kernel='linear', probability=True, class_weight='balanced')

    try:
        clf.fit(X, Y)
    except ValueError:
        # Gracefully handle training errors (e.g. if only single class is present)
        pass

    return {'clf': clf, 'X': X, 'Y': Y}
    
def train_classifier():
    """
    Forces retraining of the SVM classifier by clearing the Streamlit resource cache.
    Useful when a new student profile is registered.
    """
    st.cache_resource.clear()
    model_data = get_trained_model()
    return bool(model_data)

def predict_attandance(class_image_np):
    """
    Runs face detection and classification on a classroom picture.
    Matches detected faces to students using the trained SVM model and 
    validates identity using Euclidean L2 distance threshold check.
    """
    # Extract embeddings for all faces present in the photo
    encodings = get_face_embeddings(class_image_np)
    
    detected_student = {}
    
    # Retrieve the trained classifier
    model_data = get_trained_model()

    if not model_data:
        return detected_student, [], len(encodings)

    clf = model_data['clf']
    x_train = model_data['X']
    y_train = model_data['Y']
    
    # Unique student IDs in training set
    all_students = sorted(list(set(y_train)))

    for encoding in encodings:
        # SVM requires at least 2 distinct classes to make a prediction
        if len(all_students) >= 2:
            predicted_id = int(clf.predict([encoding])[0])
        else: 
            # If only 1 student exists, default predict that student
            predicted_id = int(all_students[0])

        # Get original face embedding of predicted student
        student_embedding = x_train[y_train.index(predicted_id)]

        # Calculate Euclidean L2 distance to check match confidence
        best_match_score = np.linalg.norm(student_embedding - encoding)
        
        # 0.6 is the standard threshold limit for dlib facial verification
        resemblance_threshold = 0.6

        if best_match_score <= resemblance_threshold:
            detected_student[predicted_id] = True

    return detected_student, all_students, len(encodings)                