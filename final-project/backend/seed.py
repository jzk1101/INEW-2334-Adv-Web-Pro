from werkzeug.security import generate_password_hash
from app import app
from models import db, User

with app.app_context():

    admin = User.query.filter_by(username="admin").first()

    if not admin:
        admin = User(
            username="admin",
            password_hash=generate_password_hash("AdminPassword123!"),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()

        print("Administrator account created successfully")

    else:
        print("Administrator account already exists")