from flask import render_template, request, redirect, url_for, flash, session, abort
from datetime import datetime, timedelta, date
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
    if session.get('role') != 'admin': abort(403)
    t_treks = Trek.query.count()
    t_staff = User.query.filter_by(role='staff').count()
    t_users = User.query.filter_by(role='trekker').count()
    t_bookings = Booking.query.count()
    pending_list = User.query.filter_by(role='staff', status='pending').all()
    return render_template('admin/dashboard.html', total_treks=t_treks, total_staff=t_staff, total_users=t_users, total_bookings=t_bookings, pending_staff=pending_list)


@app.route('/admin/treks', methods=['GET', 'POST'])
def admin_treks():
    if session.get('role') != 'admin': abort(403)
    if request.method == 'POST':
        t_name = request.form.get('trek_name', '').strip()
        loc = request.form.get('location', '').strip()
        diff = request.form.get('difficulty')
        dur = request.form.get('duration', type=int)
        slots = request.form.get('total_slots', type=int)
        s_date = request.form.get('start_date')
        staff_id = request.form.get('assigned_staff_id', type=int)
        
        if not t_name or not loc or not s_date or not dur or not slots:
            flash('Please fill all mandatory fields.', 'danger')
            return redirect(url_for('admin_treks'))
            
        if dur <= 0 or dur > 365:
            flash('Duration must be a positive number up to 365 days.', 'danger')
            return redirect(url_for('admin_treks'))
            
        date1 = datetime.strptime(s_date, '%Y-%m-%d').date()
        
        if date1 < date.today():
            flash('Start date cannot be in the past.', 'danger')
            return redirect(url_for('admin_treks'))
            
        date2 = date1 + timedelta(days=dur)
        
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

@app.route('/admin/treks/edit/<int:trek_id>', methods=['GET', 'POST'])
def edit_trek(trek_id):
    if session.get('role') != 'admin': abort(403)
    t = Trek.query.get_or_404(trek_id)
    
    if request.method == 'POST':
        t.trek_name = request.form.get('trek_name', '').strip()
        t.location = request.form.get('location', '').strip()
        t.difficulty = request.form.get('difficulty')
        
        dur = request.form.get('duration', type=int)
        if dur <= 0 or dur > 365:
            flash('Duration must be a positive number up to 365 days.', 'danger')
            return redirect(url_for('edit_trek', trek_id=t.id))
        t.duration = dur
        
        # Recalculate slots simply
        old_total = t.total_slots
        new_total = request.form.get('total_slots', type=int)
        booked_slots = old_total - t.available_slots
        t.total_slots = new_total
        t.available_slots = max(0, new_total - booked_slots)
        
        t.status = request.form.get('status')
        
        s_date = request.form.get('start_date')
        date1 = datetime.strptime(s_date, '%Y-%m-%d').date()
        t.start_date = date1
        
        # Automatically recalculate end date on edit as well
        t.end_date = date1 + timedelta(days=dur)
        
        staff_id = request.form.get('assigned_staff_id', type=int)
        t.assigned_staff_id = staff_id if staff_id and staff_id > 0 else None
        
        db.session.commit()
        flash('Trek updated successfully!', 'success')
        return redirect(url_for('admin_treks'))
        
    staff_list = User.query.filter_by(role='staff', status='active').all()
    return render_template('admin/edit_trek.html', trek=t, approved_staff=staff_list)

@app.route('/admin/treks/delete/<int:trek_id>', methods=['POST'])
def delete_trek(trek_id):
    if session.get('role') != 'admin': abort(403)
    t = Trek.query.get_or_404(trek_id)
    db.session.delete(t)
    db.session.commit()
    flash('Trek route removed successfully.', 'success')
    return redirect(url_for('admin_treks'))

@app.route('/admin/staff')
def admin_staff():
    if session.get('role') != 'admin': abort(403)
    p_staff = User.query.filter_by(role='staff', status='pending').all()
    a_staff = User.query.filter_by(role='staff', status='active').all()
    b_staff = User.query.filter_by(role='staff', status='blacklisted').all()
    return render_template('admin/staff.html', pending_staff=p_staff, approved_staff=a_staff, blacklisted_staff=b_staff)

@app.route('/admin/staff/action/<int:staff_id>/<string:action>', methods=['POST'])
def staff_action(staff_id, action):
    if session.get('role') != 'admin': abort(403)
    s = User.query.filter_by(id=staff_id, role='staff').first_or_404()
    if action == 'approve': s.status = 'active'
    elif action == 'reject': db.session.delete(s)
    elif action == 'blacklist': s.status = 'blacklisted'
    elif action == 'activate': s.status = 'active'
    db.session.commit()
    flash('Staff status updated.', 'success')
    return redirect(url_for('admin_staff'))

@app.route('/admin/users')
def admin_users():
    if session.get('role') != 'admin': abort(403)
    all_users = User.query.filter_by(role='trekker').all()
    return render_template('admin/users.html', users=all_users)

@app.route('/admin/users/action/<int:user_id>/<string:action>', methods=['POST'])
def user_action(user_id, action):
    if session.get('role') != 'admin': abort(403)
    u = User.query.filter_by(id=user_id, role='trekker').first_or_404()
    if action == 'blacklist': u.status = 'blacklisted'
    elif action == 'activate': u.status = 'active'
    db.session.commit()
    flash('User status updated.', 'success')
    return redirect(url_for('admin_users'))

@app.route('/admin/bookings')
def admin_bookings():
    if session.get('role') != 'admin': abort(403)
    b_list = Booking.query.order_by(Booking.booking_date.desc()).all()
    return render_template('admin/bookings.html', bookings=b_list)

@app.route('/admin/search')
def admin_search():
    if session.get('role') != 'admin': abort(403)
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
    user_id = session.get('user_id')
    assigned_treks = Trek.query.filter_by(assigned_staff_id=user_id).all()
    trek_data = []
    for t in assigned_treks:
        booked_count = Booking.query.filter_by(trek_id=t.id, status='booked').count()
        trek_data.append({'trek': t, 'count': booked_count})
    return render_template('staff/dashboard.html', trek_list=trek_data)

@app.route('/staff/trek/<int:trek_id>')
def staff_trek_detail(trek_id):
    if session.get('role') != 'staff': abort(403)
    t = Trek.query.get_or_404(trek_id)
    if t.assigned_staff_id != session.get('user_id'): abort(403)
    all_bookings = Booking.query.filter_by(trek_id=t.id).all()
    return render_template('staff/trek_detail.html', trek=t, bookings=all_bookings)

@app.route('/staff/trek/<int:trek_id>/update', methods=['POST'])
def staff_update_trek(trek_id):
    if session.get('role') != 'staff': abort(403)
    t = Trek.query.get_or_404(trek_id)
    if t.assigned_staff_id != session.get('user_id'): abort(403)
    
    new_slots = request.form.get('available_slots', type=int)
    new_stat = request.form.get('status')
    
    if new_slots is not None:
        if new_slots < 0 or new_slots > t.total_slots:
            flash('Slots cannot be negative or exceed total capacity!', 'danger')
            return redirect(url_for('staff_trek_detail', trek_id=t.id))
        t.available_slots = new_slots
        
    if new_stat:
        t.status = new_stat
        if new_stat == 'Completed':
            for b in Booking.query.filter_by(trek_id=t.id, status='booked').all():
                b.status = 'Completed'
                
    db.session.commit()
    flash('Trek settings updated successfully!', 'success')
    return redirect(url_for('staff_trek_detail', trek_id=t.id))

@app.route('/staff/profile', methods=['GET', 'POST'])
def staff_profile():
    if session.get('role') != 'staff': abort(403)
    u = User.query.get_or_404(session.get('user_id'))
    if request.method == 'POST':
        u.name = request.form.get('name', '').strip()
        u.phone = request.form.get('phone', '').strip()
        new_pw = request.form.get('password', '')
        if not u.name or not u.phone:
            flash('Fields cannot be saved empty.', 'danger')
            return render_template('staff/profile.html', user=u)
        if new_pw:
            if len(new_pw) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('staff/profile.html', user=u)
            u.set_pass(new_pw)
        db.session.commit()
        session['name'] = u.name
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('staff_dashboard'))
    return render_template('staff/profile.html', user=u)



@app.route('/user/dashboard')
def user_dashboard():
    if session.get('role') != 'trekker': abort(403)
    user_id = session.get('user_id')
    search_name = request.args.get('trek_name', '').strip()
    search_loc = request.args.get('location', '').strip()
    search_diff = request.args.get('difficulty', '')
    
    query = Trek.query.filter(Trek.status.in_(['Open', 'Approved']))
    if search_name: query = query.filter(Trek.trek_name.ilike(f'%{search_name}%'))
    if search_loc: query = query.filter(Trek.location.ilike(f'%{search_loc}%'))
    if search_diff and search_diff in ['Easy', 'Moderate', 'Hard']: query = query.filter(Trek.difficulty == search_diff)
        
    available_list = query.all()
    my_bookings = Booking.query.filter_by(user_id=user_id, status='booked').all()
    return render_template('user/dashboard.html', available_treks=available_list, active_bookings=my_bookings, trek_name=search_name, location=search_loc, difficulty=search_diff)

@app.route('/user/book/<int:trek_id>', methods=['POST'])
def user_book_trek(trek_id):
    if session.get('role') != 'trekker': abort(403)
    user_id = session.get('user_id')
    t = Trek.query.get_or_404(trek_id)
    
    if t.status != 'Open':
        flash('Booking failed! This trek is not open for registration.', 'danger')
        return redirect(url_for('user_dashboard'))
    if t.available_slots <= 0:
        flash('Booking failed! This trek has no open slots left.', 'danger')
        return redirect(url_for('user_dashboard'))
    if Booking.query.filter_by(user_id=user_id, trek_id=t.id, status='booked').first():
        flash('You have already booked a ticket for this trek!', 'warning')
        return redirect(url_for('user_dashboard'))
        
    new_booking = Booking(user_id=user_id, trek_id=t.id, status='booked')
    t.available_slots -= 1
    db.session.add(new_booking)
    db.session.commit()
    flash(f'Successfully registered for "{t.trek_name}"!', 'success')
    return redirect(url_for('user_dashboard'))

@app.route('/user/cancel/<int:booking_id>', methods=['POST'])
def user_cancel_booking(booking_id):
    if session.get('role') != 'trekker': abort(403)
    b = Booking.query.get_or_404(booking_id)
    if b.user_id != session.get('user_id'): abort(403)
    if b.status != 'booked':
        flash('This booking cannot be cancelled.', 'danger')
        return redirect(url_for('user_dashboard'))
        
    b.status = 'Cancelled'
    b.trek.available_slots += 1
    db.session.commit()
    flash('Your registration has been cancelled.', 'info')
    return redirect(url_for('user_dashboard'))

@app.route('/user/history')
def user_history():
    if session.get('role') != 'trekker': abort(403)
    user_id = session.get('user_id')
    # Shows all historical lines (Booked, Cancelled, or Completed records)
    history = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).all()
    return render_template('user/history.html', bookings=history)

@app.route('/user/profile', methods=['GET', 'POST'])
def user_profile():
    if session.get('role') != 'trekker': abort(403)
    u = User.query.get_or_404(session.get('user_id'))
    if request.method == 'POST':
        u.name = request.form.get('name', '').strip()
        u.phone = request.form.get('phone', '').strip()
        new_pw = request.form.get('password', '')
        if not u.name or not u.phone:
            flash('Fields cannot be blank.', 'danger')
            return render_template('user/profile.html', user=u)
        if new_pw:
            if len(new_pw) < 6:
                flash('Password must be at least 6 characters.', 'danger')
                return render_template('user/profile.html', user=u)
            u.set_pass(new_pw)
        db.session.commit()
        session['name'] = u.name
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('user_dashboard'))
    return render_template('user/profile.html', user=u)