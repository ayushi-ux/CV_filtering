import os
from PyPDF2 import PdfReader
import docx2txt
import pandas as pd
import pytesseract
import re
from collections import Counter
import json
from PIL import Image
import fitz  
import pytesseract


pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"  #it's neccsary.it is for if our CV is in picture \ canva type design.


def extract_text(file_path):
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        try:
            
            reader = PdfReader(file_path)
            text = " ".join([page.extract_text() or "" for page in reader.pages])
            if text.strip():
                return text

          
            text = ""
            doc = fitz.open(file_path)
            for page in doc:
                pix = page.get_pixmap()
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                text += pytesseract.image_to_string(img)
            return text
        except Exception as e:
            print("PDF Extraction error:", e)
            return ""

   
    elif ext == ".docx":
        return docx2txt.process(file_path) or ""

   
    elif ext == ".txt":
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()

    return ""


def extract_email(text):
    return re.findall(r'[\w\.-]+@[\w\.-]+',text)

def extract_phone(text):
    return re.findall(r'\+?\d[\d\s-]{8,15}',text)

def extract_name(text):
    for line in text.split("\n"):
        if line.strip() and "@" not in line and not line.lower().startswith(("phone","email")):
            return line.strip()
    return None

def extract_education(text):
    degrees = ["B.Tech", "M.Tech", "MBA", "MCA", "BCA", "PhD", 
               "Bachelor", "Master", "University", "College", "Institute"]
    edu = []
    for line in text.split("\n"):
        if any(d.lower() in line.lower() for d in degrees):
            edu.append(line.strip())
    return edu

def extract_skills(text, predefined_skills):
    return [s for s in predefined_skills if s.lower() in text.lower()]

def keyword_frequency(text,keywords):
    words = text.lower().split()
    counter = Counter(words)
    return {kw: counter[kw.lower()] for kw in keywords}

def detect_projects_internships(text):
    return{
        "projects":"project" in text.lower(),
        "internships": "internship" in text.lower()
    }

def process_cv(file_path ,skills ,keywords):
    text =  extract_text(file_path)
    return{
        "file":os.path.basename(file_path),
        "name": extract_name(text),
        "emails": extract_email(text),
        "phones": extract_phone(text),
        "education": extract_education(text),
        "skill_found": extract_skills(text, skills),
        "keyword_freq": keyword_frequency(text,keywords),
        "projects_internships":detect_projects_internships(text)
    }

def process_all(folder="data/"):
    skills = ["Python","Java","C++","HTMl","Javascript","React","Flutter"]
    keywords = ["Project","Intership","teamwork"]

    results= []
    for f in os.listdir(folder):
        if f.endswith((".pdf",".docx",".txt")):
            results.append(process_cv(os.path.join(folder,f),skills,keywords))

    with open("outputs/cv_results.json","w",encoding="utf-8") as f:
       json.dump(results, f, indent=2)

    df=pd.DataFrame(results)
    df.to_excel("outputs/cv_results.xlsx", index=False)

process_all()

