
# AI Resume Analyzer

An AI-powered resume analyzer that compares resumes against job descriptions and generates personalized feedback using the OpenAI API.

## Features

- Upload resumes in PDF and DOCX formats.
- Extract resume text automatically.
- Compare resumes with job descriptions.
- Identify matching and missing skills.
- Analyze strengths and experience gaps.
- Generate improvement suggestions.
- Download analysis reports in Markdown format.

## Tech Stack

- Python
- Streamlit
- OpenAI API
- PyPDF
- python-docx
- python-dotenv

## Project Workflow

1. Upload your resume.
2. Paste the job description.
3. Extract resume text.
4. Analyze the resume using an LLM.
5. Generate structured feedback.
6. Download the final report.

## Installation

Clone the repository:

    git clone https://github.com/Ramendra7700/AI-Resume-Analyzer.git

Navigate to the project:

    cd AI-Resume-Analyzer

Install dependencies:

    pip install -r requirements.txt

Create a `.env` file:

    OPENAI_API_KEY=your_api_key
    OPENAI_MODEL=your_model_name

Run the application:

    streamlit run AI_Resume_App.py

## Author

Ramendra Pratap Singh
