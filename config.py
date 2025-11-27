import os
from dotenv import load_dotenv
load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    # Example for local MongoDB:
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/student_support_db")
    UPLOAD_FOLDER = os.getenv("UPLOAD_FOLDER", "static/uploads")
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024  # 50 MB
