from backend.config.db import records_col
from datetime import datetime


def save_record(record: dict):
    record["created_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    result = records_col.insert_one(record)
    record["_id"] = str(result.inserted_id)
    return record


def get_all_records():
    records = list(records_col.find().sort("created_at", -1))
    for r in records:
        r["_id"] = str(r["_id"])
    return records


def get_fraud_records():
    records = list(records_col.find({"status": "FRAUD DETECTED"}).sort("created_at", -1))
    for r in records:
        r["_id"] = str(r["_id"])
    return records


def get_verified_records():
    records = list(records_col.find({"status": "VERIFIED"}).sort("created_at", -1))
    for r in records:
        r["_id"] = str(r["_id"])
    return records


def get_records_by_user(email):
    records = list(records_col.find({"user_email": email.lower()}).sort("created_at", -1))
    for r in records:
        r["_id"] = str(r["_id"])
    return records


def clear_all_records():
    records_col.delete_many({})
