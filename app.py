from flask import Flask, render_template, request, redirect, session, url_for
from database import db, LoginAttempt, BlockedIP
from detector import check_brute_force, is_blocked, send_alert

app = Flask(__name__)
app.secret_key = "bfds_secret_key_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///bfds.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)

VALID_USERS = {"admin": "securepass123"}

def record_attempt(ip, username, success=False):
    attempt = LoginAttempt(ip=ip, username=username, success=success)
    db.session.add(attempt)
    db.session.commit()
    if not success:
        check_brute_force(ip)

@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    ip = request.remote_addr

    # ⚠️ Block check ONLY on login page
    if is_blocked(ip):
        return render_template("login.html", error="🚫 Your IP is blocked due to too many failed attempts.")

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if VALID_USERS.get(username) == password:
            record_attempt(ip, username, success=True)
            session["user"] = username
            return redirect("/dashboard")
        else:
            record_attempt(ip, username, success=False)
            error = "❌ Invalid username or password"

    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    attempts = LoginAttempt.query.order_by(
        LoginAttempt.timestamp.desc()).limit(50).all()
    blocked = BlockedIP.query.all()
    return render_template("dashboard.html",
                           attempts=attempts, blocked=blocked)

# ✅ SECRET ADMIN ROUTE - NO LOGIN NEEDED - NO IP CHECK
@app.route("/admin/dashboard")
def admin_dashboard():
    attempts = LoginAttempt.query.order_by(
        LoginAttempt.timestamp.desc()).limit(50).all()
    blocked = BlockedIP.query.all()
    return render_template("dashboard.html",
                           attempts=attempts, blocked=blocked)

# ✅ UNBLOCK ROUTE - NO LOGIN NEEDED
@app.route("/unblock/<ip_address>")
def unblock(ip_address):
    blocked = BlockedIP.query.filter_by(ip=ip_address).first()
    if blocked:
        db.session.delete(blocked)
        db.session.commit()
        print(f"[✅] IP {ip_address} has been unblocked!")
    return redirect("/admin/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("[✅] Database tables created!")
    app.run(debug=True)
