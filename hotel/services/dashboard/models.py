from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class SystemSetting(db.Model):
    key = db.Column(db.String(50), primary_key=True)
    value = db.Column(db.String(200))

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True)
    role = db.Column(db.String(20)) # 'admin', 'guest', 'staff'
    otp_secret = db.Column(db.String(10)) # Mock MFA
    
    # Profile Data
    full_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    passport = db.Column(db.String(20))

class Room(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(10), unique=True)
    type = db.Column(db.String(50))
    price = db.Column(db.Float)
    status = db.Column(db.String(20), default='VACANT')

class BillingTx(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    desc = db.Column(db.String(200))
    amount = db.Column(db.Float)
    balance_before = db.Column(db.Float)
    balance_after = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
