from backend.config.db import users_col
from datetime import datetime


def create_user(name, email, password):
    user = {
        "name":       name,
        "email":      email.lower(),
        "password":   password,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    users_col.insert_one(user)
    return user


def find_user_by_email(email):
    return users_col.find_one({"email": email.lower()})


def email_exists(email):
    return users_col.find_one({"email": email.lower()}) is not None
