# routes.py
from flask import render_template, request, redirect, url_for, flash, session, abort
from models import db, User, Trek, Booking
from app import app

@app.route('/')
def index():
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin_dashboard'))
        elif role == 'staff':
            return redirect(url_for('staff_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        # FIXED: Lowercase email comparison to avoid duplication bypasses
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_pass(password):
            flash('Invalid email or password.', 'danger')
            return render_template('login.html')
            
        if user.status == 'blacklisted':
            flash('Your account has been blacklisted. Access denied.', 'danger')
            return render_template('login.html')
            
        # FIXED: Explicitly stop pending staff from gaining entry
        if user.role == 'staff' and user.status == 'pending':
            flash('Your staff account is pending admin approval.', 'warning')
            return render_template('login.html')
            
        session['user_id'] = user.id
        session['role'] = user.role
        session['name'] = user.name
        
        flash(f'Welcome back, {user.name}!', 'success')
        return redirect(url_for('index'))
        
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        name = request.form.get('full_name', '').strip()
        email = request.form.get('email', '').strip().lower() # Normalize case
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()
        role = request.form.get('role', 'trekker')
        
        # FIXED: Strong backend logic assertions to protect your app from bypasses
        if not name or not email or not password or not phone:
            flash('Please fill in all required fields.', 'danger')
            return render_template('register.html')
            
        if len(password) < 6:
            flash('Password must be at least 6 characters long.', 'danger')
            return render_template('register.html')
            
        if len(phone) != 10 or not phone.isdigit():
            flash('Please provide a valid 10-digit phone number.', 'danger')
            return render_template('register.html')
            
        if User.query.filter_by(email=email).first():
            flash('Email address already registered.', 'danger')
            return render_template('register.html')
            
        status = 'pending' if role == 'staff' else 'active'
        
        new_user = User(name=name, email=email, phone=phone, role=role, status=status)
        new_user.set_pass(password)
        db.session.add(new_user)
        db.session.commit()
        
        if role == 'staff':
            flash('Registration successful! Staff accounts require admin approval before logging in.', 'success')
        else:
            flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))
        
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# --- Core Dashboards ---
@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Dashboard (Milestone 2 Shell)</h1>"

@app.route('/staff/dashboard')
def staff_dashboard():
    if session.get('role') != 'staff': abort(403)
    return "<h1>Staff Dashboard (Milestone 3 Shell)</h1>"

@app.route('/user/dashboard')
def user_dashboard():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User Dashboard (Milestone 4 Shell)</h1>"

# FIXED: temporary stubs preventing base.html routing BuildErrors
@app.route('/admin/treks')
def admin_treks():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Treks Placeholder</h1>"

@app.route('/admin/staff')
def admin_staff():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Staff Placeholder</h1>"

@app.route('/admin/users')
def admin_users():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Users Placeholder</h1>"

@app.route('/admin/bookings')
def admin_bookings():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Bookings Placeholder</h1>"

@app.route('/admin/search')
def admin_search():
    if session.get('role') != 'admin': abort(403)
    return "<h1>Admin Search Placeholder</h1>"

@app.route('/user/history')
def user_history():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User History Placeholder</h1>"

@app.route('/user/profile')
def user_profile():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User Profile Placeholder</h1>"