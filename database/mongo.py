from pymongo import MongoClient, ASCENDING, TEXT
from config import Config

client = MongoClient(Config.MONGO_URI)
db = client.get_default_database() if client is not None else None

# Ensure indexes
db.users.create_index([("email", ASCENDING)], unique=True)
db.notes.create_index([("title", TEXT), ("subject", TEXT)])
db.resources.create_index([("title", TEXT), ("category", TEXT)])
db.certificates.create_index([("student_id", ASCENDING)])
