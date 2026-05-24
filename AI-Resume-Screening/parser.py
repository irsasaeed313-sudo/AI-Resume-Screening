import pdfminer.high_level

SKILLS = [
    "python", "flask", "machine learning", "sql",
    "html", "css", "javascript", "react", "django", "api"
]

def extract_text(file_path):
    return pdfminer.high_level.extract_text(file_path).lower()


def extract_skills(text):
    found = []
    for skill in SKILLS:
        if skill in text:
            found.append(skill)
    return found