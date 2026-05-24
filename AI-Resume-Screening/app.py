from flask import Flask, render_template, request
import os

from parser import extract_text, extract_skills
from matcher import match_resume

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

# ---------------- APP ----------------
app = Flask(__name__)

# ---------------- DATABASE ----------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///results.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200))
    score = db.Column(db.Float)
    skills = db.Column(db.String(500))
    date = db.Column(db.DateTime, default=datetime.utcnow)

# create DB once
with app.app_context():
    db.create_all()

# ---------------- UPLOAD FOLDER ----------------
UPLOAD_FOLDER = "uploads"
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")


# ---------------- UPLOAD + AI ----------------
@app.route('/upload', methods=['POST'])
def upload_files():

    job_desc = request.form['job']
    files = request.files.getlist('resumes')

    results = []

    for file in files:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        text = extract_text(filepath)
        score = match_resume(text, job_desc)
        skills = extract_skills(text)

        db.session.add(Result(
            name=file.filename,
            score=score,
            skills=",".join(skills)
        ))
        db.session.commit()

        results.append({
            "name": file.filename,
            "score": score,
            "skills": skills
        })

    results = sorted(results, key=lambda x: x['score'], reverse=True)
    best = results[0] if results else None

    return render_template("result.html", results=results, best=best)


# ---------------- PDF REPORT ----------------
@app.route('/download_pdf')
def download_pdf():

    results = Result.query.all()

    pdf_file = "AI_Resume_Report.pdf"
    doc = SimpleDocTemplate(pdf_file)

    styles = getSampleStyleSheet()
    elements = []

    title = Paragraph("AI Resume Screening Report", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    data = [["Candidate", "Score", "Skills"]]

    for r in results:
        data.append([r.name, f"{r.score}%", r.skills])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.grey),
        ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
        ('GRID', (0,0), (-1,-1), 0.5, colors.black),
        ('PADDING', (0,0), (-1,-1), 8),
    ]))

    elements.append(table)
    doc.build(elements)

    return "PDF Report Generated Successfully!"


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)