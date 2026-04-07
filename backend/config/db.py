from pymongo import MongoClient
from dotenv import load_dotenv
import os

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '..', '.env'))

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/certverify")

client = MongoClient(MONGO_URI)
db     = client["certverify"]

# Collections
users_col   = db["users"]
records_col = db["records"]

print(f"[OK] Connected to MongoDB: {db.name}")
