from flask import Flask, render_template
from config import Config
from models import db, User, Trek, Booking

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

import routes

with app.app_context():
    db.create_all()
    # Programmatic admin pre-creation setup
    admin = User.query.filter_by(role='admin').first()
    if not admin:
        admin = User(
            name='System Administrator',
            email='admin@trek.com',
            phone='9999999999',
            role='admin',
            status='active'
        )
        admin.set_pass('admin123')
        db.session.add(admin)
        db.session.commit()


if __name__ == "__main__":
    app.run(debug=True)