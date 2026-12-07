
import json
import os
import streamlit as st
from dotenv import load_dotenv

from docx import Document
from pypdf import PdfReader
from openai import OpenAI


# Load environment variables
load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL")


# Report sections
REPORT_SECTIONS = [
    ("strengths", "Strengths"),
    ("gaps", "Gaps"),
    ("missing_or_weak_skills", "Missing or Weak Skills"),
    ("improvement_suggestions", "Improvement Suggestions"),
    ("overall_summary", "Overall Summary"),
]


def extract_resume_text(uploaded_file):
    """Extract plain text from uploaded PDF or DOCX resume."""

    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        reader = PdfReader(uploaded_file)
        pages = []

        for page in reader.pages:
            pages.append(page.extract_text() or "")

        return "\n".join(pages).strip()

    elif file_name.endswith(".docx"):
        doc = Document(uploaded_file)
        paragraphs = []

        for p in doc.paragraphs:
            paragraphs.append(p.text or "")

        return "\n".join(paragraphs).strip()

    return ""


def analyse_resume(resume_text, job_description):
    """LLM call #1: Convert resume and job description into structured JSON."""

    client = OpenAI(api_key=API_KEY)

    instructions = """
    You compare a resume against a job description.

    Reply with JSON only. Use exactly these keys.
    Every value must be a list of strings.

    {
        "candidates_skills": [],
        "candidates_experiences": [],
        "candidates_qualifications": [],
        "required_skills": [],
        "preferred_skills": [],
        "matching_skills": [],
        "missing_skills": [],
        "gaps": []
    }

    Rules:
    - Use only information that actually appears in the resume or job description.
    - Never invent skills, employers, job titles, dates, etc.
    - "missing_skills" means skills requested in the job description
      that are not mentioned in the resume.
    - Leave a list empty when there is nothing to report.
    """

    user_message = f"""
    Compare this resume against the job description.

    RESUME:
    {resume_text}

    JOB DESCRIPTION:
    {job_description}
    """

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=user_message,
        text={"format": {"type": "json_object"}},
    )

    return json.loads(response.output_text)


def generate_final_report(structured_analysis):
    """LLM call #2: Convert structured JSON into a readable report."""

    client = OpenAI(api_key=API_KEY)

    instructions = """
    You write short, honest resume feedback for a candidate.

    You receive JSON created from a resume and a job description.

    Reply with JSON only, using exactly these keys.
    Every value must be a string.

    {
        "strengths": "",
        "gaps": "",
        "missing_or_weak_skills": "",
        "improvement_suggestions": "",
        "overall_summary": ""
    }

    Rules:

    - Write the first four values as Markdown bullet lists.
    - Write the overall_summary as one short paragraph.
    - Never leave a value empty.
    - If a section has nothing to report, use a bullet such as:
      "- Nothing further was identified from the provided resume."
    - Put specific tools and technologies in missing_or_weak_skills.
    - Put experience, qualifications and responsibilities in gaps.
    - Avoid repeating the same information in multiple sections.
    - Base everything on the JSON provided. Do not invent anything.
    - You only know what this resume mentions, not what the candidate
      can actually do.
    - Never use the words "lacks", "lacking", "no experience",
      "no exposure", "does not know", or "does not have".
    - Do not give a numeric score or percentage.
    """

    user_message = f"""
    Turn this structured data into resume feedback
    and reply with JSON.

    {json.dumps(structured_analysis, indent=2)}
    """

    response = client.responses.create(
        model=MODEL,
        instructions=instructions,
        input=user_message,
        text={"format": {"type": "json_object"}},
    )

    report = json.loads(response.output_text)

    # Ensure every report section contains a value
    for key, _ in REPORT_SECTIONS:
        value = report.get(key, "")

        if isinstance(value, list):
            value = "\n".join("- " + str(point) for point in value)

        report[key] = value or "- Nothing was reported for this section."

    return report


def create_downloadable_report(final_report):
    """Build Markdown report for downloading."""

    lines = ["# Resume Analysis"]

    for key, heading in REPORT_SECTIONS:
        lines.append(f"## {heading}")
        lines.append(final_report[key])

    return "\n\n".join(lines)


# Streamlit application
def main():

    st.set_page_config(page_title="AI Resume Analyzer")

    st.title("AI Resume Analyzer")

    st.write(
        "Upload your resume and paste a job description "
        "to identify strengths, gaps and improvement areas."
    )

    upload_file = st.file_uploader(
        "Upload your resume",
        type=["pdf", "docx"]
    )

    job_description = st.text_area(
        "Paste the job description",
        height=200
    )

    if st.button("Analyse Resume"):

        # Validate resume upload
        if upload_file is None:
            st.warning("Please upload your resume.")
            st.stop()

        # Validate job description
        if not job_description.strip():
            st.warning("Please paste the job description.")
            st.stop()

        # Validate API key
        if not API_KEY:
            st.error("No API key found in the .env file.")
            st.stop()

        if not MODEL:
            st.error("No model found. Please set OPENAI_MODEL in .env.")
            st.stop()

        # Extract resume text
        try:
            resume_text = extract_resume_text(upload_file)

        except Exception as error:
            st.error(f"Could not read the resume: {error}")
            st.stop()

        if not resume_text:
            st.warning(
                "No text could be extracted from your resume. "
                "Try another PDF or DOCX file."
            )
            st.stop()

        # Perform resume analysis
        with st.spinner("Analysing your resume..."):

            try:
                structured_analysis = analyse_resume(
                    resume_text,
                    job_description
                )

                final_report = generate_final_report(
                    structured_analysis
                )

                st.session_state["final_report"] = final_report

            except Exception as error:
                st.error(f"The analysis failed: {error}")
                st.stop()

    # Display report outside the button block
    if "final_report" in st.session_state:

        final_report = st.session_state["final_report"]

        st.divider()

        st.subheader("Analysis Result")

        for key, heading in REPORT_SECTIONS:
            st.markdown("### " + heading)
            st.markdown(final_report[key])

        st.download_button(
            label="Download the report",
            data=create_downloadable_report(final_report),
            file_name="resume_analysis.md",
            mime="text/markdown"
        )


if __name__ == "__main__":
    main()

                  


               
          

                


                  


               
          

                

