# routes.py
from flask import render_template, request, redirect, url_for, flash, session, abort
from datetime import datetime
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
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        
        user = User.query.filter_by(email=email).first()
        if not user or not user.check_pass(password):
            flash('Invalid email or password.', 'danger')
            return render_template('login.html')
            
        if user.status == 'blacklisted':
            flash('Your account has been blacklisted. Access denied.', 'danger')
            return render_template('login.html')
            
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
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()
        role = request.form.get('role', 'trekker')
        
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



@app.route('/admin/dashboard')
def admin_dashboard():
    if session.get('role') != 'admin': 
        abort(403)
    
    t_treks = Trek.query.count()
    t_staff = User.query.filter_by(role='staff').count()
    t_users = User.query.filter_by(role='trekker').count()
    t_bookings = Booking.query.count()
    
    pending_list = User.query.filter_by(role='staff', status='pending').all()
    
    return render_template(
        'admin/dashboard.html',
        total_treks=t_treks,
        total_staff=t_staff,
        total_users=t_users,
        total_bookings=t_bookings,
        pending_staff=pending_list
    )

@app.route('/admin/treks', methods=['GET', 'POST'])
def admin_treks():
    if session.get('role') != 'admin': 
        abort(403)
        
    if request.method == 'POST':
        t_name = request.form.get('trek_name', '').strip()
        loc = request.form.get('location', '').strip()
        diff = request.form.get('difficulty')
        dur = request.form.get('duration', type=int)
        slots = request.form.get('total_slots', type=int)
        s_date = request.form.get('start_date')
        e_date = request.form.get('end_date')
        staff_id = request.form.get('assigned_staff_id', type=int)
        
        if not t_name or not loc or not s_date or not e_date or not dur or not slots:
            flash('Please fill all mandatory fields.', 'danger')
            return redirect(url_for('admin_treks'))
            
        date1 = datetime.strptime(s_date, '%Y-%m-%d').date()
        date2 = datetime.strptime(e_date, '%Y-%m-%d').date()
        
        new_trek = Trek(
            trek_name=t_name,
            location=loc,
            difficulty=diff,
            duration=dur,
            total_slots=slots,
            available_slots=slots,
            assigned_staff_id=staff_id if staff_id and staff_id > 0 else None,
            status='Approved',
            start_date=date1,
            end_date=date2
        )
        db.session.add(new_trek)
        db.session.commit()
        flash('Trek created successfully!', 'success')
        return redirect(url_for('admin_treks'))
        
    all_treks = Trek.query.all()
    staff_list = User.query.filter_by(role='staff', status='active').all()
    return render_template('admin/treks.html', treks=all_treks, approved_staff=staff_list)

@app.route('/admin/treks/delete/<int:trek_id>', methods=['POST'])
def delete_trek(trek_id):
    if session.get('role') != 'admin': 
        abort(403)
    t = Trek.query.get_or_404(trek_id)
    db.session.delete(t)
    db.session.commit()
    flash('Trek route removed successfully.', 'success')
    return redirect(url_for('admin_treks'))

@app.route('/admin/staff')
def admin_staff():
    if session.get('role') != 'admin': 
        abort(403)
    p_staff = User.query.filter_by(role='staff', status='pending').all()
    a_staff = User.query.filter_by(role='staff', status='active').all()
    b_staff = User.query.filter_by(role='staff', status='blacklisted').all()
    return render_template('admin/staff.html', pending_staff=p_staff, approved_staff=a_staff, blacklisted_staff=b_staff)

@app.route('/admin/staff/action/<int:staff_id>/<string:action>', methods=['POST'])
def staff_action(staff_id, action):
    if session.get('role') != 'admin': 
        abort(403)
    s = User.query.filter_by(id=staff_id, role='staff').first_or_404()
    
    if action == 'approve':
        s.status = 'active'
    elif action == 'reject':
        db.session.delete(s)
    elif action == 'blacklist':
        s.status = 'blacklisted'
    elif action == 'activate':
        s.status = 'active'
        
    db.session.commit()
    flash('Staff roster updated.', 'success')
    return redirect(url_for('admin_staff'))

@app.route('/admin/users')
def admin_users():
    if session.get('role') != 'admin': 
        abort(403)
    all_users = User.query.filter_by(role='trekker').all()
    return render_template('admin/users.html', users=all_users)

@app.route('/admin/users/action/<int:user_id>/<string:action>', methods=['POST'])
def user_action(user_id, action):
    if session.get('role') != 'admin': 
        abort(403)
    u = User.query.filter_by(id=user_id, role='trekker').first_or_404()
    
    if action == 'blacklist':
        u.status = 'blacklisted'
    elif action == 'activate':
        u.status = 'active'
        
    db.session.commit()
    flash('Trekker status adjusted.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/bookings')
def admin_bookings():
    if session.get('role') != 'admin': 
        abort(403)
    b_list = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=b_list)

@app.route('/admin/search')
def admin_search():
    if session.get('role') != 'admin': 
        abort(403)
        
    q = request.args.get('query', '').strip()
    res = {'trekkers': [], 'staff': [], 'treks': []}
    
    if q:
        res['trekkers'] = User.query.filter((User.role == 'trekker') & (User.name.ilike(f'%{q}%'))).all()
        res['staff'] = User.query.filter((User.role == 'staff') & (User.name.ilike(f'%{q}%'))).all()
        res['treks'] = Trek.query.filter(Trek.trek_name.ilike(f'%{q}%')).all()
            
    return render_template('admin/search.html', query=q, results=res)



@app.route('/staff/dashboard')
def staff_dashboard():
    if session.get('role') != 'staff': abort(403)
    return "<h1>Staff Dashboard (Milestone 3 Shell)</h1>"

@app.route('/user/dashboard')
def user_dashboard():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User Dashboard (Milestone 4 Shell)</h1>"

@app.route('/user/history')
def user_history():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User History Placeholder</h1>"

@app.route('/user/profile')
def user_profile():
    if session.get('role') != 'trekker': abort(403)
    return "<h1>User Profile Placeholder</h1>"