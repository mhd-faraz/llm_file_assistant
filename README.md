# LLM File Assistant

An AI-powered resume assistant using Groq LLM and Python.

## Setup

1. Clone the project
2. Create virtual environment:
   python3 -m venv venv
   source venv/bin/activate
3. Install dependencies:
   pip install -r requirements.txt
4. Create .env file:
   GROQ_API_KEY="your_groq_key_here"

## Run

python llm_file_assistant.py

## Example Queries

- "List all files in the resumes folder"
- "Read the file resumes/resume_faraz.txt"
- "Search for Python in resumes/resume_faraz.txt"
- "Read resumes/resume_faraz.txt and write a summary to output/summary_faraz.txt"

## Project Structure

llm-file-assistant/
├── fs_tools.py          # File system tools
├── llm_file_assistant.py # LLM integration
├── requirements.txt      # Dependencies
├── resumes/              # Resume files
└── output/               # Generated summaries
