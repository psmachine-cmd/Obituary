from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from config import Config
from flask import Response

app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

class Obituary(db.Model):
    __tablename__ = "obituaries"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    date_of_birth = db.Column(db.Date, nullable=False)
    date_of_death = db.Column(db.Date, nullable=False)
    content = db.Column(db.Text, nullable=False)
    author = db.Column(db.String(100), nullable=False)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)
    slug = db.Column(db.String(255), unique=True, nullable=False)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
  return render_template(
    "obituary_form.html",
    page_title="Submit an Obituary",
    meta_description="Submit an obituary to our online memorial platform."
)

@app.route("/submit_obituary", methods=["POST"])
def submit_obituary():
    try:
        name = request.form.get("name")
        date_of_birth = datetime.strptime(
            request.form.get("date_of_birth"), "%Y-%m-%d"
        ).date()
        date_of_death = datetime.strptime(
            request.form.get("date_of_death"), "%Y-%m-%d"
        ).date()
        content = request.form.get("content")
        author = request.form.get("author")

        slug = name.lower().replace(" ", "-")

        obituary = Obituary(
            name=name,
            date_of_birth=date_of_birth,
            date_of_death=date_of_death,
            content=content,
            author=author,
            slug=slug
        )

        db.session.add(obituary)
        db.session.commit()

        flash("Obituary submitted successfully!", "success")

    except Exception as e:

        db.session.rollback()
        flash(f"Error: {e}", "danger")

    return redirect(url_for("home"))

@app.route("/view_obituaries")
def view_obituaries():

    page = request.args.get("page", 1, type=int)
    obituaries = Obituary.query.order_by(
        Obituary.submission_date.desc()
    ).paginate(page=page, per_page=5)

    return render_template(
        "view_obituaries.html",
        obituaries=obituaries,
        page_title="View Obituaries",
        meta_description="Browse recently submitted obituaries."
    )

@app.route("/sitemap.xml")
def sitemap():

    with open("templates/sitemap.xml", "r") as sitemap_file:

        xml = sitemap_file.read()

    return Response(xml, mimetype="application/xml")

if __name__ == "__main__":
    app.run(debug=True)