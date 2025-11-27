# Student Learning Support Application (Flask + MongoDB)

## Quick Start

1) Create and activate a virtual environment
```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Configure environment (optional)
Create a `.env` file next to `config.py` if you want to override defaults:
```env
SECRET_KEY=change-me
MONGO_URI=mongodb://localhost:27017/student_support_db
UPLOAD_FOLDER=static/uploads
```

4) Run MongoDB locally (or point MONGO_URI to your MongoDB Atlas).

5) Start the server
```bash
python app.py
```
Visit http://localhost:5000

6) Create an admin account
- Go to `/register` and choose role "admin" to upload notes and add resources.

## Collections

- users(email unique), notes, resources, certificates

## Notes
- File uploads are stored under `static/uploads/notes` and `static/uploads/certificates`.
- Change `MAX_CONTENT_LENGTH` in `config.py` to control max upload size.
