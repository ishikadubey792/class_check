import streamlit as st 
from PIL import Image

@st.dialog("Capture or Upload Photos")
def add_photos_dialog():
    st.write('Add classroom photos to scan for attendance..')

    if 'photo_tab' not in st.session_state:
        st.session_state.photo_tab = 'Camera'
    
    t1,t2 = st.columns(2)

    with t1: 
        type_camera = "primary" if st.session_state.photo_tab == 'Camera' else "tertiary"
        if st.button("Camera", type=type_camera, icon=":material/photo:",width='stretch'):
            st.session_state.photo_tab = 'Camera'
    
    with t2: 
        type_upload = "primary" if st.session_state.photo_tab == 'Upload' else "tertiary"
        if st.button("Upload Photos", type=type_upload, icon=":material/upload:",width='stretch'):
            st.session_state.photo_tab = 'Upload'    
   
    if st.session_state.photo_tab == 'Camera':
        cam_photo = st.camera_input('Take Snapshot', key = 'dialog_cam')
        if cam_photo:
            st.session_state.attendance_images.append(Image.open(cam_photo))
            st.toast('Photo Captured')
            st.rerun()
    
    if st.session_state.photo_tab == 'Upload':
        uploaded_files = st.file_uploader('Choose image files', accept_multiple_files=True, type = ['png','jpg','jpeg'])
        if uploaded_files:
            for file in uploaded_files:
                st.session_state.attendance_images.append(Image.open(file))
            st.toast(f'Added {len(uploaded_files)} photo(s) successfully!')
            st.rerun()
    st.divider()

    if st.button('Done', type='primary',width='stretch'):
        st.rerun()