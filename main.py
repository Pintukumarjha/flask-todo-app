from flask import Flask, request, jsonify, render_template, redirect, url_for
from config import Config
from extensions import db
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

from models import Task  # 👈 import AFTER app + db setup


@app.route("/")
def task_list():
    tasks = db.session.query(Task).order_by(Task.created_at.desc()).all()
    return render_template("index.html", tasks=tasks)


@app.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json()

    if not data or "title" not in data:
        return jsonify({"error": "Title is required"}), 400

    task = Task(
        title=data["title"],
        description=data.get("description"),
        due_date=datetime.strptime(
            data["due_date"], "%Y-%m-%d"
        ).date() if data.get("due_date") else None
    )

    db.session.add(task)
    db.session.commit()

    return jsonify({
        "id": task.id,
        "title": task.title,
        "status": task.status
    }), 201

@app.route("/api/tasks", methods=["GET"])
def get_tasks():
    tasks = db.session.query(Task).all()

    result = []
    for task in tasks:
        result.append({
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "status": task.status,
            "created_at": task.created_at.isoformat()
        })

    return jsonify(result), 200


@app.route("/api/tasks/<int:task_id>",methods=["GET"])
def get_task(task_id):
    task = db.session.query(Task).get(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    return jsonify({
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "status": task.status,
        "created_at": task.created_at.isoformat()
    }), 200




@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    task=db.session.query(Task).get(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404
    data=request.get_json()
    if "title" in data:
        task.title=data["title"]
    if "description" in data:
        task.description=data["description"]
    if "due_date" in data:
        task.due_date=datetime.strptime(data["due_date"], "%Y-%m-%d").date()
    if "status" in data:
        task.status=data["status"]
    db.session.commit()
    return jsonify({
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "status": task.status,
        "created_at": task.created_at.isoformat()
    }), 200
    
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    task = db.session.query(Task).get(task_id)
    if not task:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()

    return jsonify({"message": "Task deleted successfully"}), 200





@app.route("/add", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        due_date = request.form.get("due_date")

        if not title:
            return "Title is required", 400

        task = Task(
            title=title,
            description=description,
            due_date=datetime.strptime(due_date, "%Y-%m-%d").date()
            if due_date else None
        )

        db.session.add(task)
        db.session.commit()

        return redirect(url_for("task_list"))

    return render_template("add_task.html")

@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task_ui(task_id):
    task = Task.query.get(task_id)
    if task:
        db.session.delete(task)
        db.session.commit()
    return redirect(url_for("task_list"))


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task_ui(task_id):
    task = Task.query.get(task_id)
    if task:
        task.status = "completed"
        db.session.commit()
    return redirect(url_for("task_list"))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    task = Task.query.get(task_id)
    if not task:
        return "Task not found", 404

    if request.method == "POST":
        task.title = request.form.get("title")
        task.description = request.form.get("description")

        due_date = request.form.get("due_date")
        task.due_date = (
            datetime.strptime(due_date, "%Y-%m-%d").date()
            if due_date else None
        )

        task.status = request.form.get("status")

        db.session.commit()
        return redirect(url_for("task_list"))

    return render_template("edit_task.html", task=task)




if __name__ == "__main__":
    app.run(debug=True)
