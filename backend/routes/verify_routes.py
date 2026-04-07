from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from backend.models.record_model import save_record
from functools import wraps
import uuid, os, math
from datetime import datetime
from werkzeug.utils import secure_filename

verify_bp = Blueprint("verify", __name__)

UPLOAD_FOLDER      = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(field, label):
    f = request.files.get(field)
    if f and allowed_file(f.filename):
        name = secure_filename(f"{uuid.uuid4().hex}_{f.filename}")
        f.save(os.path.join(UPLOAD_FOLDER, name))
        return name
    flash(f"Please upload a valid {label} (PDF/JPG/PNG).", "error")
    return None


def generate_expected_credit_score(income):
    if income <= 0:
        return 300, 400, 350
    base = 300 + min(500, int(math.log(income / 10000 + 1, 1.4) * 40))
    base = max(300, min(850, base))
    return max(300, base - 40), min(900, base + 40), base


def get_credit_rating(score):
    if score >= 800: return "Excellent", "#2e7d32"
    if score >= 740: return "Very Good",  "#388e3c"
    if score >= 670: return "Good",       "#f57f17"
    if score >= 580: return "Fair",       "#e65100"
    return "Poor", "#c62828"


def detect_fraud(income, actual, expected, bank_balance, profit):
    flags = []
    if abs(actual - expected) > 100:
        d = "lower" if actual < expected else "higher"
        flags.append(f"Credit score ({actual}) is {abs(actual-expected)} pts {d} than expected ({expected}) for income ₹{income:,.0f}")
    if bank_balance < income * 0.05:
        flags.append(f"Bank balance ₹{bank_balance:,.0f} too low vs income ₹{income:,.0f}")
    if profit > income * 3:
        flags.append(f"Profit ₹{profit:,.0f} suspiciously high vs income ₹{income:,.0f}")
    if profit < 0:
        flags.append("Negative profit declared")
    return flags


def get_suggestions(actual, expected, bank_balance, income, profit):
    tips = []
    diff = expected - actual
    if actual < 580:
        tips += [
            {"icon": "💳", "title": "Pay All Bills On Time",
             "desc": "Payment history is the biggest factor. Set auto-pay for all EMIs and credit card bills."},
            {"icon": "🚫", "title": "Stop Applying for Multiple Loans",
             "desc": "Each application triggers a hard inquiry. Avoid applying for 6+ months."},
            {"icon": "📉", "title": "Reduce Outstanding Debt",
             "desc": "Pay down existing loans aggressively to signal financial stability."},
        ]
    elif actual < 670:
        tips += [
            {"icon": "💳", "title": "Keep Credit Utilization Below 30%",
             "desc": "High utilization hurts your score. Keep usage under 30% of your credit limit."},
            {"icon": "📅", "title": "Never Miss an EMI Payment",
             "desc": "Even one missed payment can drop your score by 50–100 points."},
            {"icon": "🏦", "title": "Maintain a Healthy Bank Balance",
             "desc": f"Aim for at least ₹{income * 0.2:,.0f} (20% of income) in your bank."},
        ]
    elif actual < 740:
        tips += [
            {"icon": "📊", "title": "Diversify Your Credit Mix",
             "desc": "A mix of secured and unsecured credit improves your score profile."},
            {"icon": "🔄", "title": "Keep Old Credit Accounts Open",
             "desc": "Older accounts increase your average credit age — don't close them."},
            {"icon": "💰", "title": "Document Your Income Properly",
             "desc": "File ITR regularly to raise your expected credit score ceiling."},
        ]
    elif actual < 800:
        tips += [
            {"icon": "⭐", "title": f"Only {800 - actual} Points to Excellent!",
             "desc": "Focus on zero missed payments for 12 months to reach 800+."},
            {"icon": "📈", "title": "Request a Credit Limit Increase",
             "desc": "Higher limit without more spending lowers your utilization ratio."},
            {"icon": "🧾", "title": "Dispute Errors in Credit Report",
             "desc": "Check CIBIL/Experian for errors and dispute them for free."},
        ]
    else:
        tips += [
            {"icon": "🏆", "title": "Excellent Score — Maintain It!",
             "desc": "Keep paying on time and avoid unnecessary credit applications."},
            {"icon": "🎯", "title": "Leverage Your Score for Better Rates",
             "desc": "Negotiate lower interest rates on home loans, car loans, and credit cards."},
            {"icon": "🔒", "title": "Monitor Your Credit Regularly",
             "desc": "Check your credit report every 3 months to catch fraud early."},
        ]
    if diff > 40:
        tips.append({"icon": "🎯", "title": f"Close the {diff}-Point Gap",
                     "desc": f"Your score is {diff} pts below expected. Focus on timely payments and lower utilization."})
    if bank_balance < income * 0.1:
        tips.append({"icon": "🏦", "title": "Build Your Bank Balance",
                     "desc": f"Balance ₹{bank_balance:,.0f} is low vs income ₹{income:,.0f}. Aim for at least 10% of annual income."})
    return tips[:5]


# ── STEP 1: Income + Docs ──────────────────────────────────
@verify_bp.route("/verify/step1", methods=["GET", "POST"])
@login_required
def step1():
    if request.method == "POST":
        try:
            income       = float(request.form["income"])
            bank_balance = float(request.form["bank_balance"])
            profit       = float(request.form["profit"])
        except ValueError:
            flash("Please enter valid numeric values.", "error")
            return redirect(url_for("verify.step1"))

        income_doc   = save_upload("income_doc",   "income certificate")
        passbook_doc = save_upload("passbook_doc", "bank passbook")
        profit_doc   = save_upload("profit_doc",   "profit document")

        if not all([income_doc, passbook_doc, profit_doc]):
            return redirect(url_for("verify.step1"))

        cs_low, cs_high, cs_expected = generate_expected_credit_score(income)

        session["verify"] = {
            "income": income, "bank_balance": bank_balance, "profit": profit,
            "income_doc": income_doc, "passbook_doc": passbook_doc, "profit_doc": profit_doc,
            "cs_expected": cs_expected, "cs_low": cs_low, "cs_high": cs_high,
        }
        return redirect(url_for("verify.step2"))

    return render_template("verify_step1.html", user=session["user"])


# ── STEP 2: Show Generated Score ───────────────────────────
@verify_bp.route("/verify/step2")
@login_required
def step2():
    v = session.get("verify")
    if not v:
        return redirect(url_for("verify.step1"))
    rating, color = get_credit_rating(v["cs_expected"])
    return render_template("verify_step2.html", user=session["user"],
                           income=v["income"], cs_expected=v["cs_expected"],
                           cs_low=v["cs_low"], cs_high=v["cs_high"],
                           rating=rating, rating_color=color)


# ── STEP 3: Upload Credit Cert + Compare ──────────────────
@verify_bp.route("/verify/step3", methods=["GET", "POST"])
@login_required
def step3():
    v = session.get("verify")
    if not v:
        return redirect(url_for("verify.step1"))

    rating, color = get_credit_rating(v["cs_expected"])

    if request.method == "POST":
        try:
            actual_score = int(request.form["credit_score"])
        except ValueError:
            flash("Please enter a valid credit score.", "error")
            return redirect(url_for("verify.step3"))

        credit_doc = save_upload("credit_doc", "credit score certificate")
        if not credit_doc:
            return redirect(url_for("verify.step3"))

        income      = v["income"]
        cs_expected = v["cs_expected"]
        diff        = actual_score - cs_expected

        if abs(diff) <= 40:
            match_status  = "matched"
            match_message = f"Your credit score ({actual_score}) perfectly matches expected ({cs_expected}) for income ₹{income:,.0f}"
        elif diff < 0:
            match_status  = "low"
            match_message = f"Your credit score ({actual_score}) is {abs(diff)} pts lower than expected ({cs_expected}) for income ₹{income:,.0f}"
        else:
            match_status  = "high"
            match_message = f"Your credit score ({actual_score}) is {diff} pts higher than expected ({cs_expected}) for income ₹{income:,.0f}"

        fraud_flags = detect_fraud(income, actual_score, cs_expected, v["bank_balance"], v["profit"])

        record = {
            "id":           str(uuid.uuid4())[:8],
            "user_email":   session["user"]["email"],
            "user_name":    session["user"]["name"],
            "income":       income,
            "bank_balance": v["bank_balance"],
            "profit":       v["profit"],
            "income_doc":   v["income_doc"],
            "passbook_doc": v["passbook_doc"],
            "profit_doc":   v["profit_doc"],
            "credit_doc":   credit_doc,
            "cs_expected":  cs_expected,
            "cs_low":       v["cs_low"],
            "cs_high":      v["cs_high"],
            "actual_score": actual_score,
            "match_status": match_status,
            "match_message":match_message,
            "fraud_flags":  fraud_flags,
            "status":       "FRAUD DETECTED" if fraud_flags else "VERIFIED",
            "submitted_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

        # ✅ Save to MongoDB
        save_record(record)
        session.pop("verify", None)

        suggestions = get_suggestions(actual_score, cs_expected, v["bank_balance"], income, v["profit"])

        return render_template("result.html", record=record,
                               match_status=match_status,
                               match_message=match_message,
                               fraud_flags=fraud_flags,
                               suggestions=suggestions)

    return render_template("verify_step3.html", user=session["user"],
                           income=v["income"], cs_expected=v["cs_expected"],
                           cs_low=v["cs_low"], cs_high=v["cs_high"],
                           rating=rating, rating_color=color)
