"""MIS2001 Assignment 3 - Backend API service.

Serves a REST API for a simple task tracker.
Database layer is separated: local default uses SQLite, containerized
deployment uses PostgreSQL (configured via DATABASE_URL env var).
"""
import os

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
CORS(app)

# ---------------------------------------------------------------------------
# Database configuration (separated from application logic)
# ---------------------------------------------------------------------------
DB_USER = os.environ.get("POSTGRES_USER", "mis2001")
DB_PASSWORD = os.environ.get("POSTGRES_PASSWORD", "mis2001")
DB_HOST = os.environ.get("POSTGRES_HOST", "localhost")
DB_PORT = os.environ.get("POSTGRES_PORT", "5432")
DB_NAME = os.environ.get("POSTGRES_DB", "tasks")

DATABASE_URL = os.environ.get("DATABASE_URL")
if not DATABASE_URL and os.environ.get("POSTGRES_HOST"):
    # Containerized / explicit PostgreSQL setup
    DATABASE_URL = (
        f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    )
if not DATABASE_URL:
    # Plain local run: fall back to a file-based SQLite database
    DATABASE_URL = f"sqlite:///{os.path.join(os.path.dirname(__file__), 'tasks.db')}"
app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URL
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    done = db.Column(db.Boolean, default=False, nullable=False)

    def to_dict(self):
        return {"id": self.id, "title": self.title, "done": self.done}


# ---------------------------------------------------------------------------
# REST API
# ---------------------------------------------------------------------------
@app.get("/api/health")
def health():
    return jsonify(status="ok")


@app.get("/api/tasks")
def list_tasks():
    tasks = Task.query.order_by(Task.id).all()
    return jsonify([t.to_dict() for t in tasks])


@app.post("/api/tasks")
def create_task():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify(error="title is required"), 400
    task = Task(title=title, done=False)
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.put("/api/tasks/<int:task_id>")
def update_task(task_id: int):
    task = Task.query.get_or_404(task_id)
    data = request.get_json(silent=True) or {}
    if "title" in data and data["title"].strip():
        task.title = data["title"].strip()
    if "done" in data:
        task.done = bool(data["done"])
    db.session.commit()
    return jsonify(task.to_dict())


@app.delete("/api/tasks/<int:task_id>")
def delete_task(task_id: int):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify(deleted=task_id)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
def ensure_tables():
    with app.app_context():
        db.create_all()


if __name__ == "__main__":
    ensure_tables()
    app.run(host="0.0.0.0", port=5000, debug=True)
