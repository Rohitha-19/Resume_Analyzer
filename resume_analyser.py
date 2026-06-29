import re
import gradio as gr
import PyPDF2

# 1. SKILL KNOWLEDGE BASE
SKILL_LIST = [
    "python", "java", "javascript", "c++", "c#", "typescript", "kotlin", "swift",
    "go", "ruby", "php", "r", "scala", "perl", "haskell", "react", "angular",
    "vue", "html", "css", "nodejs", "flask", "django", "fastapi", "machine learning",
    "deep learning", "nlp", "computer vision", "tensorflow", "keras", "pytorch",
    "scikit-learn", "pandas", "numpy", "sql", "mysql", "postgresql", "mongodb",
    "redis", "aws", "azure", "gcp", "docker", "kubernetes", "git", "linux",
    "opencv", "arduino", "esp32", "iot", "rest api", "graphql",
]


# 2. CORE LOGIC FUNCTIONS
def extract_text_from_pdf(file_path: str) -> str:
    """Reads a PDF file, extracts text, and cleans up chaotic spacing/newlines."""
    try:
        with open(file_path, "rb") as f:
            text = " ".join(
                p.extract_text() for p in PyPDF2.PdfReader(f).pages if p.extract_text()
            )
        return re.sub(r"\s+", " ", text)
    except Exception as e:
        return f"Error reading PDF: {e}"


def extract_skills(text: str) -> set:
    """Finds unique keywords safely supporting spaces/symbols like C++ and C#."""
    t_lower = text.lower()
    return {
        s
        for s in SKILL_LIST
        if re.search(rf"(?<![a-zA-Z0-9]){re.escape(s)}(?![a-zA-Z0-9])", t_lower)
    }


def analyze_resume(pdf_file, job_desc: str) -> str:
    """Validates inputs, matches skills, calculates stats, and returns the report."""
    if not pdf_file:
        return "Please upload a PDF resume."
    if not job_desc.strip():
        return "Please paste the job description."

    resume_text = extract_text_from_pdf(pdf_file.name)
    if resume_text.startswith("Error"):
        return resume_text

    # Extract and match sets
    resume_skills = extract_skills(resume_text)
    job_skills = extract_skills(job_desc)
    matched = sorted(resume_skills & job_skills)
    missing = sorted(job_skills - resume_skills)

    # Scoring and Rating logic
    score = round((len(matched) / len(job_skills)) * 100) if job_skills else 0
    rating = (
        "🔥 STRONG MATCH"
        if score >= 80
        else "✅ GOOD MATCH"
        if score >= 60
        else "⚠️ MODERATE MATCH"
        if score >= 40
        else "❌ LOW MATCH"
    )

    # Build report
    suggestions = (
        "🎉 You have all the required skills!"
        if not missing
        else "💡 Skills to develop:\n" + "\n".join(f"  - {s}" for s in missing)
    )

    return (
        f"=== PSM Labs Resume Analyzer ===\n\n"
        f"ATS Match Score  : {score}%\n"
        f"Rating           : {rating}\n\n"
        f"Skills in Resume : {len(resume_skills)}\n"
        f"Skills Required  : {len(job_skills)}\n"
        f"Skills Matched   : {len(matched)}\n\n"
        f'Matched Skills   : {", ".join(matched) if matched else "None"}\n\n'
        f"{suggestions}"
    )


# 3. GRADIO UI
demo = gr.Interface(
    fn=analyze_resume,
    inputs=[
        gr.File(label="Upload Resume PDF", file_types=[".pdf"]),
        gr.Textbox(
            label="Job Description",
            lines=10,
            placeholder="Paste the full job description here...",
        ),
    ],
    outputs=gr.Textbox(label="ATS Analysis Report", lines=15),
    title="Resume Analyzer (ATS Simulator)",
    description="Upload your resume PDF and paste a job description to see how well they align.",
)

demo.launch(share=False)