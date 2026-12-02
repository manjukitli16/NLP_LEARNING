
import sqlite3
import json
import re
import spacy

from pathlib import Path
from docx import Document


# ==========================================
# STEP 1: GET PROJECT FOLDER LOCATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

resume_path = BASE_DIR / "resume.docx"
database_path = BASE_DIR / "resume.db"


# ==========================================
# STEP 2: CHECK AND READ WORD RESUME
# ==========================================

if not resume_path.exists():
    print("ERROR: resume.docx file not found!")
    print("Expected location:", resume_path)
    raise SystemExit

document = Document(str(resume_path))

# Read paragraphs
paragraph_text = [p.text for p in document.paragraphs]

# Read tables also
for table in document.tables:
    for row in table.rows:
        paragraph_text.append(" ".join(cell.text for cell in row.cells))

text = "\n".join(paragraph_text)

print("Resume read successfully!")


# ==========================================
# STEP 3: LOAD SPACY NLP MODEL
# ==========================================

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("ERROR: spaCy English model is not installed.")
    print("Run: python -m spacy download en_core_web_sm")
    raise SystemExit

doc = nlp(text)


# ==========================================
# STEP 4: EXTRACT CANDIDATE NAME
# ==========================================

names = []

for ent in doc.ents:
    if ent.label_ == "PERSON":
        names.append(ent.text)

# Remove duplicate names
names = list(dict.fromkeys(names))

if names:
    candidate_name = names[0]
else:
    # Fallback: use the first non-empty line
    candidate_name = next(
        (line.strip() for line in text.splitlines() if line.strip()),
        "Not Found"
    )


# ==========================================
# STEP 5: EXTRACT PHONE NUMBER
# ==========================================

phone_pattern = r'(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)'

phones = re.findall(phone_pattern, text)

phones = list(dict.fromkeys(phones))

phone_number = ", ".join(phones) if phones else "Not Found"


# ==========================================
# STEP 6: EXTRACT EMAIL ADDRESS
# ==========================================

email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

emails = re.findall(email_pattern, text)

emails = list(dict.fromkeys(emails))

email_address = ", ".join(emails) if emails else "Not Found"


# ==========================================
# STEP 7: EXTRACT TECHNICAL SKILLS
# ==========================================

known_skills = [
    "Python", "Java", "C", "C++", "C#",
    "HTML", "CSS", "JavaScript",
    "MySQL", "SQL", "Oracle",
    "PHP", "React", "Node.js",
    "MongoDB", "Django", "Flask",
    "Machine Learning", "Artificial Intelligence",
    "Data Science", "Cyber Security",
    "Linux", "Git", "GitHub"
]

skills = []

for skill in known_skills:
    pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

    if re.search(pattern, text, re.IGNORECASE):
        skills.append(skill)

technical_skills = ", ".join(skills) if skills else "Not Found"


# ==========================================
# STEP 8: EXTRACT PROJECT DETAILS
# ==========================================

project_pattern = (
    r'PROJECTS?\s*:?\s*\n?'
    r'(.*?)'
    r'(?=\n\s*(?:EXPERIENCE|EDUCATION|'
    r'TECHNICAL SKILLS|SKILLS|CERTIFICATIONS)\b|\Z)'
)

project_match = re.search(
    project_pattern,
    text,
    re.IGNORECASE | re.DOTALL
)

if project_match:
    projects = project_match.group(1).strip()
else:
    projects = "Not Found"


# ==========================================
# STEP 9: EXTRACT NAMED ENTITIES
# ==========================================

entities = {
    "PERSON": set(),
    "ORG": set(),
    "GPE": set()
}

for ent in doc.ents:
    if ent.label_ in entities:
        entities[ent.label_].add(ent.text)

# Convert sets into lists for JSON storage
entity_data = {
    category: list(values)
    for category, values in entities.items()
}


# ==========================================
# STEP 10: DISPLAY EXTRACTED INFORMATION
# ==========================================

print("\n========== RESUME INFORMATION ==========")

print("Candidate Name:", candidate_name)
print("Phone Number:", phone_number)
print("Email Address:", email_address)
print("Technical Skills:", technical_skills)
print("Projects:", projects)
print("Named Entities:", entity_data)


# ==========================================
# STEP 11: CONNECT TO SQLITE DATABASE
# ==========================================

conn = sqlite3.connect(str(database_path))

cursor = conn.cursor()

print("\nDatabase connected successfully!")


# ==========================================
# STEP 12: CREATE DATABASE TABLE
# ==========================================

cursor.execute("""
CREATE TABLE IF NOT EXISTS candidates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    phone TEXT,
    email TEXT,
    skills TEXT,
    projects TEXT,
    entities TEXT
)
""")


# ==========================================
# STEP 13: INSERT RESUME INFORMATION
# ==========================================

cursor.execute("""
INSERT INTO candidates
(name, phone, email, skills, projects, entities)
VALUES (?, ?, ?, ?, ?, ?)
""", (
    candidate_name,
    phone_number,
    email_address,
    technical_skills,
    projects,
    json.dumps(entity_data)
))

conn.commit()

print("Resume details inserted successfully!")


# ==========================================
# STEP 14: DISPLAY DATABASE RECORDS
# ==========================================

cursor.execute("SELECT * FROM candidates")

records = cursor.fetchall()

print("\n========== DATABASE RECORDS ==========")

for record in records:
    print("\nCandidate ID:", record[0])
    print("Name:", record[1])
    print("Phone:", record[2])
    print("Email:", record[3])
    print("Skills:", record[4])
    print("Projects:", record[5])
    print("Entities:", record[6])


# ==========================================
# STEP 15: CLOSE DATABASE CONNECTION
# ==========================================

conn.close()

print("\nDatabase connection closed.")
print("Database saved at:", database_path)
print("\nPROGRAM EXECUTED SUCCESSFULLY!")
