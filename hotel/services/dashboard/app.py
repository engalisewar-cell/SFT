import os
import random
from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, User, Room, BillingTx, SystemSetting

app = Flask(__name__)
app.secret_key = "enterprise_secure_key"

# DB Config
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'royal_enterprise.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Mock Email Sender
def send_otp_email(email, otp):
    print(f"\n[EMAIL GATEWAY] Sending to {email}: Your Login Code is {otp}\n")
    # Write local file for easy access
    try:
        with open(r'C:\Users\HP\Desktop\otp.txt', 'w') as f:
            f.write(f"Your Royal Stay Login Code: {otp}")
    except Exception as e:
        print(f"Error writing OTP file: {e}")
    return True

with app.app_context():
    db.create_all()
    # Seed Admin if missing
    if not User.query.filter_by(username='admin').first():
        db.session.add(User(username='admin', email='admin@royal.com', role='admin', full_name='System Administrator'))
        db.session.add(User(username='guest', email='vip@gmail.com', role='guest', full_name='Bruce Wayne'))
        db.session.add(Room(number='101', type='Royal Suite', price=5000, status='OCCUPIED'))
        db.session.commit()

@app.route('/')
def index(): return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    step = request.form.get('step')
    
    if step == '1':
        # Step 1: Check Username & Password
        username = request.form.get('username')
        user = User.query.filter_by(username=username).first()
        if user:
            # Generate OTP
            otp = str(random.randint(1000, 9999))
            session['pending_user'] = user.id
            session['otp'] = otp
            send_otp_email(user.email, otp)
            return render_template('verify_otp.html', email=user.email) # MFA Step
        else:
            flash("User not found", "danger")
            return redirect(url_for('index'))
            
    elif step == '2':
        # Step 2: Verify OTP
        otp_input = request.form.get('otp')
        if otp_input == session.get('otp'):
            user = User.query.get(session['pending_user'])
            session['user_id'] = user.id
            session['role'] = user.role
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid Code", "danger")
            return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_reports')) # Admin Lands on Reports
    else:
        return redirect(url_for('guest_home'))

# --- ADMIN: REPORTS & SETTINGS ---

@app.route('/admin/reports')
def admin_reports():
    transactions = BillingTx.query.order_by(BillingTx.timestamp.desc()).all()
    revenue = sum(t.amount for t in transactions)
    return render_template('admin/reports.html', txs=transactions, revenue=revenue)

@app.route('/admin/settings')
def admin_settings():
    settings = SystemSetting.query.all()
    return render_template('admin/settings.html', settings=settings)

# --- GUEST: PROFILE & PAYMENTS ---

@app.route('/guest/home')
def guest_home():
    user = User.query.get(session['user_id'])
    # Calculate Balance
    txs = BillingTx.query.filter_by(guest_id=user.id).all()
    balance = sum(t.amount for t in txs)
    return render_template('guest/home.html', user=user, balance=balance)

@app.route('/guest/profile', methods=['GET', 'POST'])
def guest_profile():
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        user.full_name = request.form.get('full_name')
        user.email = request.form.get('email')
        user.phone = request.form.get('phone')
        db.session.commit()
        flash("Profile Updated", "success")
    return render_template('guest/profile.html', user=user)

@app.route('/guest/buy', methods=['POST'])
def guest_buy():
    user_id = session['user_id']
    item = request.form.get('item')
    price = float(request.form.get('price'))
    
    # Logic: Get Balance Before
    prev_txs = BillingTx.query.filter_by(guest_id=user_id).all()
    balance_before = sum(t.amount for t in prev_txs)
    
    new_bal = balance_before + price
    
    # Record Transaction
    tx = BillingTx(guest_id=user_id, desc=f"Purchase: {item}", amount=price, 
                   balance_before=balance_before, balance_after=new_bal)
    db.session.add(tx)
    db.session.commit()
    
    flash(f"Purchase Successful. {price} AED added to bill locally.", "success")
    return redirect(url_for('guest_home'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
