from pathlib import Path
from docx import Document

resume_path = Path(__file__).parent / "resume.docx"

print("Checking:", resume_path)
print("File exists:", resume_path.exists())

if resume_path.exists():
    document = Document(str(resume_path))
    print("Word file opened successfully!")
    for paragraph in document.paragraphs:
        print(paragraph.text)
else:
    print("Resume file is missing!")