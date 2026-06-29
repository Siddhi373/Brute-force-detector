from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class LoginAttempt(db.Model):
    id        = db.Column(db.Integer, primary_key=True)
    ip        = db.Column(db.String(50))
    username  = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    success   = db.Column(db.Boolean, default=False)

class BlockedIP(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    ip         = db.Column(db.String(50), unique=True)
    blocked_at = db.Column(db.DateTime, default=datetime.utcnow)