🎓 Student Support Portal

A full-stack Flask + MongoDB web application that provides study resources, notes, certificates storage, roadmaps, and an AI-powered career guidance tool for students. Includes complete authentication, admin panel, file uploads, dashboards, and role-based access control.

🚀 Features
🔐 Authentication & Roles

User Registration & Login (Flask-Login + Bcrypt)

Role-based access control

Admin: Upload notes, add resources, manage roadmaps

Student: View, download, upload certificates, career test

📚 Notes Management

Admin can upload PDF/Docs

Students can view & download notes

MongoDB text search ($text) for quick filtering

Auto-organized storage in static/uploads/notes/

🎓 Certificate Manager

Students upload certificates (image/file or external URL)

Stores issue dates, names, and file paths

Ability to delete own certificates

Auto-organized storage in static/uploads/certificates/

🌐 Learning Resources

Admin can add helpful learning links

Searchable resource list

Categorized collection in MongoDB

🗺 Roadmaps (Career Paths)

Admin adds complete skill roadmaps

Supports multiple steps + resource links

Students can view detailed roadmaps

🤖 AI Career Recommendation System

AI logic analyzes:

Interests

Skills

Favorite subject

Work preference

Experience

And predicts best tech career such as:

Web Developer

AI/ML Engineer

Data Scientist

Cloud Engineer

Cyber Security

etc.

📊 Dashboard

A clean dashboard showing:

Total notes

Total resources

Total roadmaps

User’s certificate count

🛠 Tech Stack
Backend

Flask (Python)

Flask-Login

Flask-Bcrypt

Jinja2 Templates

Database

MongoDB (local or Atlas)

BSON ObjectId for models

Frontend

HTML, CSS, Bootstrap

Jinja2 Template rendering

Other

python-dotenv

Werkzeug secure uploads

File system storage

📁 Project Structure
project/
│── app.py
│── config.py
│── requirements.txt
│── /templates
│── /static
│── /database
│   └── mongo.py
│── /static/uploads
│   ├── notes/
│   └── certificates/
└── README.md

⚙️ Installation Guide
1️⃣ Clone the repo
git clone https://github.com/your-username/student-support-portal.git
cd student-support-portal

2️⃣ Create Virtual Environment
python -m venv .venv


Activate:

Windows:

.\.venv\Scripts\activate

3️⃣ Install Dependencies
pip install -r requirements.txt

4️⃣ Setup .env
SECRET_KEY=your-secret-key
MONGO_URI=mongodb://localhost:27017/student_support_db
UPLOAD_FOLDER=static/uploads

5️⃣ Run the App
python app.py

🧑‍💻 Future Enhancements

Admin analytics panel

Student progress tracker

AI chatbot integration

Email notifications

Mobile version
