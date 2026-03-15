# 🗄️ Text-to-SQL Job Market Chatbot

Ask questions about the job market in plain English. Claude AI converts them to SQL, runs them against a real database, and explains what it found.

## What It Does
- Converts natural language to SQL using Claude AI
- Queries a job market database (100 jobs, 15 companies, 600 skills)
- Returns results as a table with an AI-generated insight

## Tech Stack
Python · DuckDB · Streamlit · Anthropic Claude API

## Setup
```bash
pip install anthropic duckdb streamlit pandas
python seed_data.py
streamlit run app.py
```

## Part of My AI Engineering Portfolio
👉 [github.com/vaishalizilpe](https://github.com/vaishalizilpe)
