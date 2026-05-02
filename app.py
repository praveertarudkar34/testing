from flask import Flask, request, jsonify, send_from_directory
import json
import os
import re
from datetime import datetime
from PyPDF2 import PdfReader
from docx import Document

app = Flask(__name__, static_folder="static")

KNOWN_SKILLS = [
    'python', 'java', 'javascript', 'react', 'node.js', 'aws', 'docker', 'kubernetes',
    'sql', 'excel', 'power bi', 'machine learning', 'data analysis', 'project management',
    'communication', 'leadership', 'sales', 'seo', 'content marketing', 'accounting',
    'teamwork', 'html', 'css', 'git', 'linux', 'cloud', 'tensorflow', 'pandas', 'numpy',
    'financial modeling', 'audit', 'emc', 'crm', 'tableau', 'salesforce', 'photoshop'
]

ROLE_KEYWORDS = [
    'engineer', 'developer', 'analyst', 'manager', 'designer', 'consultant', 'specialist',
    'administrator', 'architect', 'scientist', 'coordinator', 'director', 'lead'
]

EDUCATION_KEYWORDS = [
    'bachelor', 'master', 'mba', 'phd', 'bs', 'ba', 'bs.', 'ms', 'b.sc', 'm.sc', 'degree',
    'high school', 'graduated', 'university', 'college'
]

def extract_keywords(text):
    words = re.findall(r"[A-Za-z#+\.\-]{2,}", text.lower())
    return [w for w in words if len(w) > 1]

def find_skills(text):
    text_lower = text.lower()
    found = []
    for skill in KNOWN_SKILLS:
        pattern = r"\b" + re.escape(skill.lower()) + r"\b"
        if re.search(pattern, text_lower) and skill not in found:
            found.append(skill)
    return found[:12]

def detect_role_title(text):
    text_lower = text.lower()
    for role in ROLE_KEYWORDS:
        pattern = r"\b" + re.escape(role) + r"\b"
        if re.search(pattern, text_lower):
            return role.capitalize()
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    if lines:
        first = lines[0]
        if len(first.split()) <= 5:
            return first[:30]
    return 'Candidate'

def estimate_experience(text):
    matches = re.findall(r"(\d+)\+?\s*(?:years|yrs|year)", text.lower())
    if matches:
        yrs = max(int(m) for m in matches)
        if yrs >= 10:
            return f"Senior · ~{yrs} yrs"
        if yrs >= 5:
            return f"Mid · ~{yrs} yrs"
        return f"Early career · ~{yrs} yrs"
    if 'senior' in text.lower():
        return 'Senior · ~8 yrs'
    if 'junior' in text.lower() or 'entry' in text.lower():
        return 'Junior · ~1-2 yrs'
    return 'Mid · ~4 yrs'

def score_section(resume_text, section):
    text_lower = resume_text.lower()
    if section == 'Contact Info':
        score = 0
        if re.search(r"[\w\.-]+@[\w\.-]+", resume_text):
            score += 40
        if re.search(r"\+?\d[\d\s\-]{7,}\d", resume_text):
            score += 40
        if 'linkedin.com' in text_lower or 'github.com' in text_lower:
            score += 20
        return min(score, 100)
    if section == 'Work History':
        score = 50
        if 'experience' in text_lower or 'worked' in text_lower:
            score += 20
        if re.search(r"\b(\d{4})\b", resume_text):
            score += 20
        if 'managed' in text_lower or 'led' in text_lower:
            score += 10
        return min(score, 100)
    if section == 'Skills':
        skills = find_skills(resume_text)
        return min(100, len(skills) * 15)
    if section == 'Education':
        score = 0
        for keyword in EDUCATION_KEYWORDS:
            if re.search(r"\b" + re.escape(keyword) + r"\b", text_lower):
                score += 20
        return min(score, 100)
    if section == 'Achievements':
        score = 30
        if re.search(r"\b(?:achieved|improved|increased|reduced|generated|delivered)\b", text_lower):
            score += 30
        if re.search(r"\b\d+%\b", text_lower):
            score += 20
        if re.search(r"\b\d+\+?\s+(?:projects|clients|leads|sales|revenue)\b", text_lower):
            score += 20
        return min(score, 100)
    if section == 'Formatting':
        score = 50
        lines = resume_text.splitlines()
        long_lines = sum(1 for line in lines if len(line) > 120)
        score -= min(long_lines * 3, 40)
        if resume_text.count('\n\n') > 1:
            score += 10
        if '·' in resume_text or '-' in resume_text:
            score += 10
        return min(max(score, 0), 100)
    return 0

def analyze_resume(resume_text, job_desc=''):
    resume_text = resume_text.strip()
    job_text = job_desc.strip()
    resume_lower = resume_text.lower()
    job_lower = job_text.lower()

    skills_found = find_skills(resume_text)
    role_title = detect_role_title(resume_text)
    experience_level = estimate_experience(resume_text)

    sections = [
        {'name': 'Contact Info', 'score': score_section(resume_text, 'Contact Info'), 'note': 'Include email, phone, and LinkedIn if available.'},
        {'name': 'Work History', 'score': score_section(resume_text, 'Work History'), 'note': 'Add measurable results and clear role timelines.'},
        {'name': 'Skills', 'score': score_section(resume_text, 'Skills'), 'note': 'List technical skills and tools used.'},
        {'name': 'Education', 'score': score_section(resume_text, 'Education'), 'note': 'Include degree, school, and graduation year.'},
        {'name': 'Achievements', 'score': score_section(resume_text, 'Achievements'), 'note': 'Highlight outcomes with numbers and impact.'},
        {'name': 'Formatting', 'score': score_section(resume_text, 'Formatting'), 'note': 'Use clean sections, bullet points, and short lines.'}
    ]

    overall_score = round(sum(section['score'] for section in sections) / len(sections))
    word_count = len(re.findall(r"\w+", resume_text))
    report_date = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    ats_score = overall_score - 5
    if job_text:
        job_keywords = [kw for kw in extract_keywords(job_text) if len(kw) > 2]
        matched = [kw for kw in job_keywords if re.search(r"\b" + re.escape(kw) + r"\b", resume_lower)]
        missing = [kw for kw in job_keywords if kw not in matched]
        ats_score = min(100, max(20, round((len(matched) / max(1, len(job_keywords))) * 100)))
    else:
        matched = []
        missing = []

    verdict = 'strong' if overall_score >= 75 else 'moderate' if overall_score >= 50 else 'weak'
    verdict_label = 'Strong Candidate' if verdict == 'strong' else 'Moderate Candidate' if verdict == 'moderate' else 'Weak Candidate'

    skills_gap = missing[:4] if job_text else [s for s in KNOWN_SKILLS if s not in skills_found][:4]
    keywords = {
        'matched': matched[:5],
        'missing': missing[:5]
    }

    strengths = []
    if sections[0]['score'] >= 70: strengths.append('Clear contact details')
    if sections[2]['score'] >= 60: strengths.append('Relevant skills list')
    if sections[4]['score'] >= 60: strengths.append('Achievement-oriented language')
    if not strengths: strengths.append('Good resume structure')

    weaknesses = []
    if sections[1]['score'] < 60: weaknesses.append('Work history needs more detail')
    if sections[3]['score'] < 60: weaknesses.append('Education section is weak or missing')
    if sections[5]['score'] < 60: weaknesses.append('Formatting could be cleaner')
    if not weaknesses: weaknesses.append('Consider more specific achievements')

    suggestions = []
    if sections[0]['score'] < 60:
        suggestions.append('Add a clear email address, phone number, and LinkedIn/GitHub link.')
    if sections[1]['score'] < 60:
        suggestions.append('Expand your work history with impact statements and dates.')
    if sections[2]['score'] < 60:
        suggestions.append('Include more technical skills and tools related to the target role.')
    if sections[3]['score'] < 60:
        suggestions.append('Add education details such as degree, school, and graduation year.')
    if sections[4]['score'] < 60:
        suggestions.append('Use metrics to quantify achievements, like revenue growth or cost savings.')
    if sections[5]['score'] < 60:
        suggestions.append('Improve formatting with bullet lists and consistent spacing.')
    if not suggestions:
        suggestions = [
            'Keep the resume concise and focused on results.',
            'Use active verbs for achievements.',
            'Match skills to the job description.',
            'Keep formatting clean and scannable.',
            'Use a strong summary or headline at the top.'
        ]

    return {
        'overallScore': overall_score,
        'atsScore': ats_score,
        'roleTitle': role_title,
        'experienceLevel': experience_level,
        'verdict': verdict,
        'verdictLabel': verdict_label,
        'sections': sections,
        'skillsFound': skills_found[:8],
        'skillsGap': skills_gap,
        'keywords': keywords,
        'summary': f"Strengths: {strengths[0]}. Weaknesses: {weaknesses[0]}. Overall impression: {verdict_label}.",
        'topStrength': strengths[0],
        'suggestions': suggestions[:5],
        'resumeWordCount': word_count,
        'analysisDate': report_date
    }

def extract_text_from_pdf(file):
    try:
        reader = PdfReader(file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except Exception as e:
        raise Exception(f"Failed to parse PDF file: {str(e)}")


def extract_text_from_docx(file):
    try:
        doc = Document(file)
        text = "\n".join([para.text for para in doc.paragraphs])
        return text
    except Exception as e:
        raise Exception(f"Failed to parse DOCX file: {str(e)}")


def read_resume_file(file):
    filename = (file.filename or "").lower()
    if filename.endswith('.docx'):
        return extract_text_from_docx(file)
    if filename.endswith('.pdf'):
        return extract_text_from_pdf(file)
    try:
        return file.read().decode('utf-8', errors='ignore')
    except Exception:
        return ""


@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    try:
        resume_text = ""
        file = request.files.get("resume")
        
        if file and file.filename:
            # File was uploaded
            resume_text = read_resume_file(file)
        else:
            # Try to get text from form
            resume_text = request.form.get("resume", "").strip()
        
        if not resume_text:
            return jsonify({"error": "No resume text provided"}), 400
        
        job_desc = request.form.get("job_description", "").strip()
        result = analyze_resume(resume_text, job_desc)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5050)
