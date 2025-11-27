from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from werkzeug.utils import secure_filename
from bson import ObjectId
import os
import datetime

from config import Config
from database.mongo import db

app = Flask(__name__)
app.config.from_object(Config)

bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"


# ---------------------- USER MODEL ----------------------
class User(UserMixin):
    def __init__(self, doc):
        self.doc = doc

    def get_id(self):
        return str(self.doc["_id"])

    @property
    def role(self):
        return self.doc.get("role", "student")

    @property
    def name(self):
        return self.doc.get("name", "")

    @property
    def email(self):
        return self.doc.get("email", "")


@login_manager.user_loader
def load_user(user_id):
    try:
        doc = db.users.find_one({"_id": ObjectId(user_id)})
        return User(doc) if doc else None
    except:
        return None
@app.context_processor
def inject_is_admin():
    return dict(is_admin=is_admin)



# ---------------------- HELPERS ----------------------
def is_admin():
    return current_user.is_authenticated and current_user.role == "admin"


def ensure_upload_dirs():
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "notes"), exist_ok=True)
    os.makedirs(os.path.join(app.config["UPLOAD_FOLDER"], "certificates"), exist_ok=True)


# ---------------------- AUTH ROUTES ----------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email").lower().strip()
        password = request.form.get("password")
        role = request.form.get("role", "student")

        if db.users.find_one({"email": email}):
            flash("Email already registered.", "warning")
            return redirect(url_for("register"))

        hash_pw = bcrypt.generate_password_hash(password).decode("utf-8")

        db.users.insert_one({
            "name": name,
            "email": email,
            "password": hash_pw,
            "role": role,
            "created_at": datetime.datetime.utcnow(),
        })

        flash("Registration successful!", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email").lower().strip()
        password = request.form.get("password")

        user = db.users.find_one({"email": email})
        if user and bcrypt.check_password_hash(user["password"], password):
            login_user(User(user))
            return redirect(url_for("dashboard"))

        flash("Invalid login credentials", "danger")

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "primary")
    return redirect(url_for("login"))


# ---------------------- DASHBOARD ----------------------
@app.route("/")
@login_required
def dashboard():
    notes_count = db.notes.count_documents({})
    resources_count = db.resources.count_documents({})
    cert_count = db.certificates.count_documents({"student_id": str(current_user.get_id())})
    roadmap_count = db.roadmaps.count_documents({})

    return render_template(
        "dashboard.html",
        notes_count=notes_count,
        resources_count=resources_count,
        cert_count=cert_count,
        roadmap_count=roadmap_count,
        is_admin=is_admin
    )



# ---------------------- NOTES ----------------------
@app.route("/notes")
@login_required
def notes_list():
    q = request.args.get("q", "").strip()
    flt = {"$text": {"$search": q}} if q else {}
    notes = list(db.notes.find(flt).sort("uploaded_at", -1))

    return render_template("notes_list.html", notes=notes, is_admin=is_admin)



@app.route("/notes/upload", methods=["GET", "POST"])
@login_required
def upload_notes():
    if not is_admin():
        flash("Only admins can upload notes.", "danger")
        return redirect(url_for("notes_list"))

    if request.method == "POST":
        title = request.form.get("title")
        subject = request.form.get("subject")
        description = request.form.get("description")
        file = request.files.get("file")

        if not title or not subject or not file:
            flash("All fields required.", "danger")
            return redirect(url_for("upload_notes"))

        ensure_upload_dirs()

        filename = secure_filename(file.filename)
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], "notes", filename)
        file.save(save_path)

        db.notes.insert_one({
            "title": title,
            "subject": subject,
            "description": description,
            "file_url": save_path.replace("\\", "/"),
            "uploaded_by": str(current_user.get_id()),
            "uploaded_at": datetime.datetime.utcnow(),
        })

        flash("Note uploaded successfully!", "success")
        return redirect(url_for("notes_list"))

    return render_template("upload_notes.html")


# ✅ ✅ Missing earlier – FIXED
@app.route("/notes/<note_id>/download")
@login_required
def download_note(note_id):
    doc = db.notes.find_one({"_id": ObjectId(note_id)})

    if not doc:
        flash("Note not found.", "danger")
        return redirect(url_for("notes_list"))

    file_path = doc["file_url"]

    if not os.path.exists(file_path):
        flash("File missing on server.", "danger")
        return redirect(url_for("notes_list"))

    directory, filename = os.path.split(file_path)
    return send_from_directory(directory, filename, as_attachment=True)


@app.route("/notes/<note_id>/delete", methods=["POST"])
@login_required
def delete_note(note_id):
    if not is_admin():
        flash("Only admins can delete notes.", "danger")
        return redirect(url_for("notes_list"))

    doc = db.notes.find_one({"_id": ObjectId(note_id)})

    if doc and os.path.exists(doc["file_url"]):
        os.remove(doc["file_url"])

    db.notes.delete_one({"_id": ObjectId(note_id)})
    flash("Note deleted!", "success")

    return redirect(url_for("notes_list"))


# ---------------------- CERTIFICATES ----------------------
@app.route("/certificates")
@login_required
def certificates():
    certs = list(
        db.certificates.find({"student_id": str(current_user.get_id())}).sort("issued_date", -1)
    )

    return render_template("certificates.html", certs=certs, is_admin=is_admin)


@app.route("/certificates/upload", methods=["GET", "POST"])
@login_required
def upload_certificate():
    if request.method == "POST":
        cert_name = request.form.get("certificate_name")
        issued_date = request.form.get("issued_date")
        url = request.form.get("certificate_url")
        file = request.files.get("file")

        if not cert_name:
            flash("Certificate name required.", "danger")
            return redirect(url_for("upload_certificate"))

        ensure_upload_dirs()

        stored_path = None
        if file and file.filename:
            filename = secure_filename(file.filename)
            save_path = os.path.join(app.config["UPLOAD_FOLDER"], "certificates", filename)
            file.save(save_path)
            stored_path = save_path.replace("\\", "/")

        db.certificates.insert_one({
            "student_id": str(current_user.get_id()),
            "certificate_name": cert_name,
            "certificate_url": url if url else stored_path,
            "issued_date": issued_date,
            "uploaded_at": datetime.datetime.utcnow(),
        })

        flash("Certificate uploaded!", "success")
        return redirect(url_for("certificates"))

    return render_template("upload_certificate.html")


@app.route("/certificates/<cert_id>/delete", methods=["POST"])
@login_required
def delete_certificate(cert_id):
    cert = db.certificates.find_one({"_id": ObjectId(cert_id)})

    if not cert:
        flash("Certificate not found.", "warning")
        return redirect(url_for("certificates"))

    if str(current_user.get_id()) != cert["student_id"] and not is_admin():
        flash("Not allowed.", "danger")
        return redirect(url_for("certificates"))

    if cert.get("certificate_url") and os.path.exists(cert["certificate_url"]):
        os.remove(cert["certificate_url"])

    db.certificates.delete_one({"_id": ObjectId(cert_id)})
    flash("Certificate deleted!", "success")

    return redirect(url_for("certificates"))


# ---------------------- RESOURCES ----------------------
@app.route("/resources")
@login_required
def resources():
    q = request.args.get("q", "").strip()
    flt = {"$text": {"$search": q}} if q else {}

    items = list(db.resources.find(flt).sort("_id", -1))
    return render_template("resources.html", items=items, q=q, is_admin=is_admin)


@app.route("/resources/add", methods=["GET", "POST"])
@login_required
def add_resource():
    if not is_admin():
        flash("Admin only.", "danger")
        return redirect(url_for("resources"))

    if request.method == "POST":
        title = request.form.get("title")
        link = request.form.get("link")
        category = request.form.get("category")

        db.resources.insert_one({
            "title": title,
            "link": link,
            "category": category,
            "added_by": str(current_user.get_id())
        })

        flash("Resource added!", "success")
        return redirect(url_for("resources"))

    return render_template("add_resource.html")


@app.route("/resources/<res_id>/delete", methods=["POST"])
@login_required
def delete_resource(res_id):
    if not is_admin():
        flash("Admin only.", "danger")
        return redirect(url_for("resources"))

    db.resources.delete_one({"_id": ObjectId(res_id)})
    flash("Resource deleted!", "success")

    return redirect(url_for("resources"))

#roadmap route

@app.route("/roadmap")
@login_required
def roadmap_list():
    roadmaps = list(db.roadmaps.find({}).sort("_id", -1))
    return render_template("roadmap_list.html", roadmaps=roadmaps, is_admin=is_admin)

@app.route("/roadmap/add", methods=["GET", "POST"])
@login_required
def add_roadmap():
    if not is_admin():
        flash("Only admin can add roadmaps.", "danger")
        return redirect(url_for("roadmap_list"))

    if request.method == "POST":
        title = request.form.get("title")
        category = request.form.get("category")
        description = request.form.get("description")
        steps = request.form.getlist("steps[]")
        resource_links = request.form.getlist("links[]")

        db.roadmaps.insert_one({
            "title": title,
            "category": category,
            "description": description,
            "steps": steps,
            "resource_links": resource_links,
            "uploaded_at": datetime.datetime.utcnow()
        })

        flash("Roadmap added!", "success")
        return redirect(url_for("roadmap_list"))

    return render_template("add_roadmap.html", is_admin=is_admin)

@app.route("/roadmap/<roadmap_id>")
@login_required
def view_roadmap(roadmap_id):
    r = db.roadmaps.find_one({"_id": ObjectId(roadmap_id)})
    return render_template("view_roadmap.html", roadmap=r, is_admin=is_admin)

@app.route("/roadmap/<roadmap_id>/delete", methods=["POST"])
@login_required
def delete_roadmap(roadmap_id):
    if not is_admin():
        flash("Not allowed", "danger")
        return redirect(url_for("roadmap_list"))

    db.roadmaps.delete_one({"_id": ObjectId(roadmap_id)})
    flash("Roadmap deleted!", "success")
    return redirect(url_for("roadmap_list"))


#Ai assisant

@app.route("/career_test", methods=["GET", "POST"])
@login_required
def career_test():
    if request.method == "POST":
        interests = request.form.getlist("interests")
        skills = request.form.getlist("skills")
        subject = request.form.get("subject")
        work_preference = request.form.get("work_preference")
        experience = request.form.get("experience")

        # Pass to AI logic
        result = predict_career(interests, skills, subject, work_preference, experience)

        return render_template("career_result.html", result=result)

    return render_template("career_test.html")


def predict_career(interests, skills, subject, work, exp):
    score = {
        "Web Developer": 0,
        "AI/ML Engineer": 0,
        "Data Scientist": 0,
        "Cyber Security": 0,
        "Cloud Engineer": 0,
        "DevOps Engineer": 0,
        "Mobile App Developer": 0,
        "UI/UX Designer": 0,
        "Blockchain Developer": 0,
    }

    # Interests logic
    if "Coding" in interests:
        score["Web Developer"] += 2
        score["Mobile App Developer"] += 2
        score["AI/ML Engineer"] += 2

    if "Math" in interests:
        score["Data Scientist"] += 3
        score["AI/ML Engineer"] += 3

    if "Design" in interests:
        score["UI/UX Designer"] += 4

    if "Security" in interests:
        score["Cyber Security"] += 5

    if "Cloud" in interests:
        score["Cloud Engineer"] += 4

    if "Automation" in interests:
        score["DevOps Engineer"] += 4

    if "Finance" in interests:
        score["Blockchain Developer"] += 4

    # Skill logic
    if "Problem Solving" in skills:
        score["AI/ML Engineer"] += 3
        score["Data Scientist"] += 3

    if "Creativity" in skills:
        score["UI/UX Designer"] += 4

    if "Logical Thinking" in skills:
        score["Web Developer"] += 3
        score["Mobile App Developer"] += 3

    # Subject logic
    if subject == "Math":
        score["AI/ML Engineer"] += 3
        score["Data Scientist"] += 4

    if subject == "Computer":
        score["Web Developer"] += 3
        score["Cloud Engineer"] += 2

    if subject == "Art":
        score["UI/UX Designer"] += 5

    # Work style
    if work == "Team Work":
        score["DevOps Engineer"] += 3
        score["Cloud Engineer"] += 3

    if work == "Solo":
        score["AI/ML Engineer"] += 2
        score["UI/UX Designer"] += 2

    # Experience
    if exp == "Beginner":
        score["Web Developer"] += 3
        score["UI/UX Designer"] += 3
    else:
        score["AI/ML Engineer"] += 2
        score["Data Scientist"] += 2

    final = max(score, key=score.get)

    return {
        "career": final,
        "score": score[final],
        "scores": score
    }


# ---------------------- SERVE UPLOADED FILES ----------------------
@app.route("/uploads/<path:filename>")
@login_required
def uploaded_file(filename):
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


# ---------------------- RUN APP ----------------------
if __name__ == "__main__":
    app.run(debug=True)
