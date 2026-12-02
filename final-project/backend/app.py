import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from dotenv import load_dotenv
from models import db, User, Project, Task
import jwt
from datetime import datetime, timedelta, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from auth import token_required

VALID_TASK_STATUSES = ("pending", "in_progress", "completed")

load_dotenv()

app = Flask(__name__)

# Application configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

# Initialize extensions
db.init_app(app)
CORS(app)

# Create database tables
with app.app_context():
    db.create_all()

def project_to_dict(project):
    return {
        "id": project.id,
        "title": project.title,
        "description": project.description,
        "user_id": project.user_id
    }

def task_to_dict(task):
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "user_id": task.user_id,
        "project_id": task.project_id
    }

# Health check endpoint
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200

@app.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    username = data.get("username")
    password = data.get("password")

    # Validate input
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Username is required"}), 400

    if not isinstance(password, str) or len(password) < 8:
        return jsonify({
            "error": "Password must be at least 8 characters"
        }), 400

    username = username.strip()

    # Check if username already exists
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Username already exists"}), 409

    # Create user
    new_user = User(
        username=username,
        password_hash=generate_password_hash(password),
        role="user"
    )

    db.session.add(new_user)
    db.session.commit()

    return jsonify({
        "message": "User registered successfully",
        "user": {
            "id": new_user.id,
            "username": new_user.username,
            "role": new_user.role
        }
    }), 201

@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    username = data.get("username")
    password = data.get("password")

    # Validate input
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "Username is required"}), 400

    if not isinstance(password, str) or not password:
        return jsonify({"error": "Password is required"}), 400

    # Retrieve user
    user = User.query.filter_by(username=username.strip()).first()

    # Verify credentials
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    # Generate JWT
    token = jwt.encode(
        {
            "user_id": user.id,
            "exp": datetime.now(timezone.utc) + timedelta(hours=1)
        },
        app.config["SECRET_KEY"],
        algorithm="HS256"
    )

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {
            "id": user.id,
            "username": user.username,
            "role": user.role
        }
    }), 200

@app.route("/api/profile", methods=["GET"])
@token_required
def profile(current_user):
    return jsonify({
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role
    }), 200


@app.route("/api/projects", methods=["POST"])
@token_required
def create_project(current_user):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    title = data.get("title")
    description = data.get("description", "")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if len(title.strip()) > 100:
        return jsonify({"error": "Title cannot exceed 100 characters"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be a string"}), 400

    new_project = Project(
        title=title.strip(),
        description=description,
        user_id=current_user.id
    )

    db.session.add(new_project)
    db.session.commit()

    return jsonify({
        "message": "Project created successfully",
        "data": project_to_dict(new_project)
    }), 201

@app.route("/api/projects", methods=["GET"])
@token_required
def get_projects(current_user):

    if current_user.role == "admin":
        projects = Project.query.all()
    else:
        projects = Project.query.filter_by(
            user_id=current_user.id 
        ).all()

    return jsonify({
        "data": [project_to_dict(project) for project in projects]
    }), 200

@app.route("/api/projects/<int:project_id>", methods=["GET"])
@token_required
def get_project(current_user, project_id):

    project = db.session.get(Project, project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    if current_user.role != "admin" and project.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    return jsonify({
        "data": project_to_dict(project)
    }), 200

@app.route("/api/projects/<int:project_id>", methods=["PUT"])
@token_required
def update_project(current_user, project_id):

    project = db.session.get(Project, project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    if current_user.role != "admin" and project.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    title = data.get("title")
    description = data.get("description", project.description)

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if len(title.strip()) > 100:
        return jsonify({"error": "Title cannot exceed 100 characters"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be a string"}), 400

    project.title = title.strip()
    project.description = description

    db.session.commit()

    return jsonify({
        "message": "Project updated successfully",
        "data": project_to_dict(project)
    }), 200

@app.route("/api/projects/<int:project_id>", methods=["DELETE"])
@token_required
def delete_project(current_user, project_id):

    project = db.session.get(Project, project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    if current_user.role != "admin" and project.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    db.session.delete(project)
    db.session.commit()

    return jsonify({
        "message": "Project deleted successfully"
    }), 200

@app.route("/api/tasks", methods=["POST"])
@token_required
def create_task(current_user):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    title = data.get("title")
    description = data.get("description", "")
    status = data.get("status", "pending")
    project_id = data.get("project_id")

    # Validate input
    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if len(title.strip()) > 100:
        return jsonify({"error": "Title cannot exceed 100 characters"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be a string"}), 400

    if status not in VALID_TASK_STATUSES:
        return jsonify({"error": "Invalid task status"}), 400

    if type(project_id) is not int or project_id <= 0:
        return jsonify({"error": "Valid project ID is required"}), 400

    # Verify project exists
    project = db.session.get(Project, project_id)

    if not project:
        return jsonify({"error": "Project not found"}), 404

    # Verify project ownership
    if current_user.role != "admin" and project.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    # Create task
    new_task = Task(
        title=title.strip(),
        description=description,
        status=status,
        user_id=project.user_id,
        project_id=project.id
    )

    db.session.add(new_task)
    db.session.commit()

    return jsonify({
        "message": "Task created successfully",
        "data": task_to_dict(new_task)
    }), 201

@app.route("/api/tasks", methods=["GET"])
@token_required
def get_tasks(current_user):

    if current_user.role == "admin":
        tasks = Task.query.all()
    else:
        tasks = Task.query.filter_by(
            user_id=current_user.id
        ).all()

    return jsonify({
        "data": [task_to_dict(task) for task in tasks]
    }), 200

@app.route("/api/tasks/<int:task_id>", methods=["GET"])
@token_required
def get_task(current_user, task_id):

    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    return jsonify({
        "data": task_to_dict(task)
    }), 200

@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
@token_required
def update_task(current_user, task_id):

    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON data"}), 400

    title = data.get("title")
    description = data.get("description", task.description)
    status = data.get("status", task.status)

    # Validate input
    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "Title is required"}), 400

    if len(title.strip()) > 100:
        return jsonify({"error": "Title cannot exceed 100 characters"}), 400

    if not isinstance(description, str):
        return jsonify({"error": "Description must be a string"}), 400

    if status not in VALID_TASK_STATUSES:
        return jsonify({"error": "Invalid task status"}), 400

    # Update task
    task.title = title.strip()
    task.description = description
    task.status = status

    db.session.commit()

    return jsonify({
        "message": "Task updated successfully",
        "data": task_to_dict(task)
    }), 200

@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
@token_required
def delete_task(current_user, task_id):

    task = db.session.get(Task, task_id)

    if not task:
        return jsonify({"error": "Task not found"}), 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return jsonify({"error": "Access denied"}), 403

    db.session.delete(task)
    db.session.commit()

    return jsonify({
        "message": "Task deleted successfully"
    }), 200

if __name__ == "__main__":
    app.run(debug=True)