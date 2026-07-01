import streamlit as st 
from PIL import Image

@st.dialog("Capture or Upload Photos")
def add_photos_dialog():
    """
    Renders an interactive Streamlit dialog modal allowing teachers to upload
    or capture classroom photos. Captured images are appended to the
    attendance_images array in the session state.
    """
    st.write('Add classroom photos to scan for attendance..')

    # Initialize tab selection state (default to Camera view)
    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'Camera'
    
    t1, t2 = st.columns(2)

    with t1: 
        # Highlight Camera button if active
        type_camera = "primary" if st.session_state.photo_tab == 'Camera' else "tertiary"
        if st.button("Camera", type=type_camera, icon=":material/photo:", width='stretch'):
            st.session_state.photo_tab = 'Camera'
    
    with t2: 
        # Highlight Upload Photos button if active
        type_upload = "primary" if st.session_state.photo_tab == 'Upload' else "tertiary"
        if st.button("Upload Photos", type=type_upload, icon=":material/upload:", width='stretch'):
            st.session_state.photo_tab = 'Upload'    
   
    # Camera Snapshot Capture Mode
    if st.session_state.photo_tab == 'Camera':
        cam_photo = st.camera_input('Take Snapshot', key='dialog_cam')
        if cam_photo:
            # Append PIL representation to attendance checklist
            st.session_state.attendance_images.append(Image.open(cam_photo))
            st.toast('Photo Captured')
            st.rerun()
    
    # Batch File Upload Mode
    if st.session_state.photo_tab == 'Upload':
        uploaded_files = st.file_uploader('Choose image files', accept_multiple_files=True, type=['png', 'jpg', 'jpeg'])
        if uploaded_files:
            # Process and append each uploaded image
            for file in uploaded_files:
                st.session_state.attendance_images.append(Image.open(file))
            st.toast(f'Added {len(uploaded_files)} photo(s) successfully!')
            st.rerun()
            
    st.divider()

    # Done action closes dialog and refreshes underlying view
    if st.button('Done', type='primary', width='stretch'):
        st.rerun()