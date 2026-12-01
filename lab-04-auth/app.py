import os
import datetime
from functools import wraps
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import jwt

app = Flask(__name__)
app.config["SECRET_KEY"] = "super-secret-course-key-2026"
db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), "auth_demo.db")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{db_path}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user")

    def to_dict(self):
        return {"id": self.id, "username": self.username, "role": self.role}

with app.app_context():
    db.create_all()

# Authentication Guard Decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")
        if not auth_header:
            return jsonify({"error": "Authorization token is missing", "status": 401}), 401
        
        parts = auth_header.split()
        if len(parts) != 2 or parts[0].lower() != "bearer":
            return jsonify({"error": "Invalid token header format. Use 'Bearer <token>'", "status": 401}), 401
        
        token = parts[1]
        try:
            payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
            current_user = db.session.get(User, int(payload["sub"]))
            if not current_user:
                return jsonify({"error": "User no longer exists", "status": 401}), 401
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired. Please log in again.", "status": 401}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid or corrupt token", "status": 401}), 401
            
        return f(current_user, *args, **kwargs)
    return decorated

@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "Username and password required"}), 400
    if User.query.filter_by(username=data["username"]).first():
        return jsonify({"error": "Username already taken"}), 409
    
    hashed_pw = generate_password_hash(data["password"], method="pbkdf2:sha256")
    new_user = User(
        username=data["username"],
        password_hash=hashed_pw,
        role=data.get("role", "user")
    )
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"message": "User registered successfully", "user": new_user.to_dict()}), 201

@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    if not data or "username" not in data or "password" not in data:
        return jsonify({"error": "Missing username or password"}), 400
        
    user = User.query.filter_by(username=data["username"]).first()
    if not user or not check_password_hash(user.password_hash, data["password"]):
        return jsonify({"error": "Invalid credentials", "status": 401}), 401
        
    token_payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=2)
    }
    token = jwt.encode(token_payload, app.config["SECRET_KEY"], algorithm="HS256")
    return jsonify({"token": token, "token_type": "Bearer", "expires_in": 7200}), 200

@app.route("/api/auth/profile", methods=["GET"])
@token_required
def get_profile(current_user):
    return jsonify({"message": "Profile access authorized", "user": current_user.to_dict()}), 200

@app.route("/api/admin/system-stats", methods=["GET"])
@token_required
def get_system_stats(current_user):
    if current_user.role != "admin":
        return jsonify({"error": "Admin access required", "status": 403}), 403
    return jsonify({"status": "healthy", "registered_users": User.query.count(), "auth_mode": "JWT"}), 200

if __name__ == "__main__":
    app.run(debug=True, port=5000)