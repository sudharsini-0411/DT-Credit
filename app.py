from flask import Flask
from dotenv import load_dotenv
import os

load_dotenv("backend/.env")

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "secret_key_123")

from backend.routes.main_routes   import main_bp
from backend.routes.auth_routes   import auth_bp
from backend.routes.verify_routes import verify_bp
from backend.routes.admin_routes  import admin_bp

app.register_blueprint(main_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(verify_bp)
app.register_blueprint(admin_bp)

# Keep /verify redirect
from flask import redirect, url_for
@app.route("/verify")
def verify_redirect():
    return redirect(url_for("verify.step1"))

if __name__ == "__main__":
    app.run(debug=True)
