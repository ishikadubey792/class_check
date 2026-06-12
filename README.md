# 🎓 ClassCheck

**ClassCheck** is a next-generation, multimodal AI-powered attendance tracking system. Built with **Streamlit** and **Supabase**, it replaces traditional roll calls with a fast, modern, and fraud-proof workflow using **Face Recognition** (FaceID) and **Voice Biometrics** (Speaker Identification).

---

## 🌟 Core Features

### 🧑‍🏫 Teacher Portal
*   **Secure Authentication:** BCrypt-hashed password authentication.
*   **Subject Management:** Create subjects, sections, and generate unique, shareable join codes.
*   **AI Face Scan Attendance:** Upload group photos of the classroom; the system detects, crops, and identifies all enrolled students in the frame in a single run.
*   **Voice Attendance:** Trigger voice recording to process bulk spoken attendance phrases.
*   **Records Ledger:** Live interactive spreadsheets showing historical attendance counts, timestamps, and percentages.

### 🧑‍🎓 Student Portal
*   **Passwordless FaceID Login:** Instant login using a real-time web camera scan.
*   **Multimodal Enrollment:** Register a face profile and enroll voice prints using standard vocal phrases.
*   **Course Enrollment:** Join subject directories using teacher-provided codes.
*   **Personal Attendance Tracking:** View private history showing total classes, present logs, and overall attendance percentage per course.

### 🧠 AI Pipelines
*   **Face Pipeline:** Powered by a pre-trained `dlib` ResNet model and a custom `scikit-learn` Support Vector Classifier (SVC) that trains dynamically on student face embeddings.
*   **Voice Pipeline:** Utilizes neural speaker verification model `Resemblyzer` and `librosa` audio segmentation to verify student identity based on vocal recordings.

---

## 🛠️ Technology Stack

*   **Frontend & UI:** Python [Streamlit](https://streamlit.io/) with custom glassmorphism styling.
*   **Database:** [Supabase](https://supabase.com/) (PostgreSQL cloud database).
*   **Machine Learning (Vision):** `dlib`, `face_recognition_models`, `scikit-learn` (SVC).
*   **Machine Learning (Audio):** `resemblyzer`, `librosa`, `torch`.
*   **Security & Utils:** `bcrypt` (hashing), `pillow` (image manipulation), `segno` (QR codes).

---

## 📁 Project Structure

```text
class_check/
├── .streamlit/
│   ├── config.toml       # Streamlit configuration
│   └── secrets.toml      # Supabase URL & Keys (git-ignored)
├── src/
│   ├── components/       # Reusable layout and modal components
│   ├── database/         # Supabase configuration & database CRUD methods
│   ├── images/           # Static asset assets (logos, mascots)
│   ├── pipelines/        # AI engines (Face recognition & Voice verification)
│   ├── Screens/          # App screens (Home, Student, Teacher portals)
│   └── ui/               # Layout CSS sheets and styling overrides
├── app.py                # Main entrypoint
├── requirements.txt      # Dependency files
└── README.md             # Project documentation
```

---

## 🚀 Installation & Setup

### Prerequisites
*   **Python 3.10 to 3.13**
*   **C++ Build Tools / CMake** (Required to compile the `dlib` library on Windows/Linux).
*   **Git**

### 1. Clone the Repository
```bash
git clone https://github.com/ishikadubey792/class_check
cd class_check
```

### 2. Create and Activate the Virtual Environment
Create a local Python virtual environment to compile and run the project safely:

**Windows (Command Prompt):**
```cmd
python -m venv venv
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
> [!TIP]
> **Windows users:** If the `dlib` installation fails, you can install a pre-compiled wheel binary matching your Python version:
> ```bash
> pip install dlib-bin
> ```

---

## 🔑 Environment Secrets Configuration

Create a file named `secrets.toml` inside the `.streamlit/` folder to link your Supabase database:

```toml
# .streamlit/secrets.toml
SUPABASE_URL = "https://your-project-id.supabase.co"
SUPABASE_KEY = "your-public-anon-key-here"
```

---

## 💻 Running the App

Start the Streamlit application using your active virtual environment:

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser to view the application interface.
