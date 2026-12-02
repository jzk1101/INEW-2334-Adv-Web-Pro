from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")

    projects = db.relationship(
        "Project", backref="owner", cascade="all, delete-orphan"
    )

    tasks = db.relationship(
        "Task", backref="owner", cascade="all, delete-orphan"
    )


class Project(db.Model):
    __tablename__ = "projects"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    tasks = db.relationship(
        "Task", backref="project", cascade="all, delete-orphan"
    )


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="pending")

    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), nullable=False
    )

    project_id = db.Column(
        db.Integer, db.ForeignKey("projects.id"), nullable=False
    )