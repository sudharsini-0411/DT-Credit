from flask import Blueprint, render_template, redirect, url_for
from backend.models.record_model import get_fraud_records, get_verified_records, clear_all_records

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin")
def admin():
    fraud_cases = get_fraud_records()
    clean_cases = get_verified_records()
    return render_template("admin.html", fraud_cases=fraud_cases, clean_cases=clean_cases)


@admin_bp.route("/admin/clear", methods=["POST"])
def clear_data():
    clear_all_records()
    return redirect(url_for("admin.admin"))
