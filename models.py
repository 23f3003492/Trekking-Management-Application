from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__='users'
    id=db.Column(db.Integer,primary_key=True)
    name=db.Column(db.String(100),nullable=False)
    email=db.Column(db.String(50),nullable=False,unique=True)
    pass_hash=db.Column(db.String(256),nullable=False)
    phone=db.Column(db.String(20),nullable=False)
    role=db.Column(db.String(20),nullable=False,default='trekker')
    status=db.Column(db.String(20),nullable=False,default='active')
    created_at=db.Column(db.DateTime,nullable=False,default=datetime.utcnow)
    
    treks = db.relationship('Trek', back_populates='staff', foreign_keys='Trek.assigned_staff_id')
    bookings = db.relationship('Booking', back_populates='user', cascade='all, delete-orphan')

    def set_pass(self,password):
        self.pass_hash=generate_password_hash(password)

    def check_pass(self,password):
        return check_password_hash(self.pass_hash,password)

    def __repr__(self):
        return f"<User {self.email} , {self.role}>"

class Trek(db.Model):
    __tablename__="treks"
    id=db.Column(db.Integer,primary_key=True)
    trek_name=db.Column(db.String(50),nullable=False)
    location=db.Column(db.String(100),nullable=False)
    difficulty=db.Column(db.String(20),nullable=False)
    duration=db.Column(db.Integer,nullable=False)
    available_slots=db.Column(db.Integer,nullable=False)
    total_slots=db.Column(db.Integer,nullable=False)
    assigned_staff_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False)
    status=db.Column(db.String,nullable=False,default='pending')
    start_date=db.Column(db.Date,nullable=False)
    end_date=db.Column(db.Date,nullable=False)

    staff=db.relationship('User',back_populates='treks',foreign_keys=[assigned_staff_id])
    bookings=db.relationship('Booking',back_populates='trek',cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Trek {self.trek_name} , {self.status}>"
    


class Booking(db.Model):
    __tablename__="bookings"
    id=db.Column(db.Integer,nullable=False,primary_key=True)
    user_id=db.Column(db.Integer,db.ForeignKey('users.id'),nullable=False)
    trek_id=db.Column(db.Integer,db.ForeignKey('treks.id'),nullable=False)
    booking_date=db.Column(db.DateTime,nullable=False,default=datetime.utcnow)
    status=db.Column(db.String(20),nullable=False,default='booked')

    user=db.relationship('User',back_populates='bookings')
    trek=db.relationship('Trek',back_populates='bookings')
    def __repr__(self):
        return f"<Booking User : {self.user_id} Trek : {self.trek_id} , {self.status}>"