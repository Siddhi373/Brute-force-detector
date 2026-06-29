from datetime import datetime, timedelta
from database import db, LoginAttempt, BlockedIP

MAX_ATTEMPTS = 5
TIME_WINDOW  = 1  # 1 minute

def check_brute_force(ip):
    since = datetime.utcnow() - timedelta(minutes=TIME_WINDOW)

    recent_failures = LoginAttempt.query.filter(
        LoginAttempt.ip        == ip,
        LoginAttempt.timestamp >= since,
        LoginAttempt.success   == False
    ).count()

    print(f"[INFO] IP {ip} has {recent_failures} failed attempts in last {TIME_WINDOW} min")

    if recent_failures >= MAX_ATTEMPTS:
        block_ip(ip)

def block_ip(ip):
    already_blocked = BlockedIP.query.filter_by(ip=ip).first()
    if not already_blocked:
        block = BlockedIP(ip=ip)
        db.session.add(block)
        db.session.commit()
        send_alert(ip)

def send_alert(ip):
    print(f"[🚨 ALERT] Brute force detected! IP {ip} has been BLOCKED at {datetime.utcnow()}")

def is_blocked(ip):
    return BlockedIP.query.filter_by(ip=ip).first() is not None