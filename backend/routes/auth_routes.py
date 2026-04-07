from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.models.user_model import create_user, find_user_by_email, email_exists

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name     = request.form["name"].strip()
        email    = request.form["email"].strip().lower()
        password = request.form["password"]

        if email_exists(email):
            flash("Email already registered. Please login.", "error")
            return redirect(url_for("auth.signup"))

        create_user(name, email, password)
        session["user"] = {"email": email, "name": name}
        flash("Account created successfully!", "success")
        return redirect(url_for("verify.step1"))

    return render_template("signup.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email    = request.form["email"].strip().lower()
        password = request.form["password"]
        user     = find_user_by_email(email)

        if not user or user["password"] != password:
            flash("Invalid email or password.", "error")
            return redirect(url_for("auth.login"))

        session["user"] = {"email": email, "name": user["name"]}
        return redirect(url_for("main.dashboard"))

    return render_template("login.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("main.landing"))
