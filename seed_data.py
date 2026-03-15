import duckdb
import pandas as pd
import random
from datetime import datetime, timedelta

# Create database
con = duckdb.connect('jobs.db')

# ── COMPANIES ──────────────────────────────────────────────
companies = [
    (1, "Apple", "Technology", "Enterprise"),
    (2, "Google", "Technology", "Enterprise"),
    (3, "Meta", "Technology", "Enterprise"),
    (4, "Stripe", "Fintech", "Mid-size"),
    (5, "Airbnb", "Travel Tech", "Mid-size"),
    (6, "Snowflake", "Data Infrastructure", "Mid-size"),
    (7, "Databricks", "Data Infrastructure", "Mid-size"),
    (8, "Palantir", "Analytics", "Mid-size"),
    (9, "Robinhood", "Fintech", "Mid-size"),
    (10, "OpenAI", "AI", "Mid-size"),
    (11, "Anthropic", "AI", "Startup"),
    (12, "Cohere", "AI", "Startup"),
    (13, "dbt Labs", "Data Tools", "Startup"),
    (14, "Fivetran", "Data Integration", "Startup"),
    (15, "Monte Carlo", "Data Quality", "Startup"),
]

con.execute("DROP TABLE IF EXISTS companies")
con.execute("""
    CREATE TABLE companies (
        company_id INTEGER,
        name VARCHAR,
        industry VARCHAR,
        size VARCHAR
    )
""")
con.executemany("INSERT INTO companies VALUES (?, ?, ?, ?)", companies)

# ── JOBS ───────────────────────────────────────────────────
titles = [
    "Data Engineer", "Senior Data Engineer", "Staff Data Engineer",
    "Analytics Engineer", "Senior Analytics Engineer",
    "ML Engineer", "AI Engineer", "LLM Engineer",
    "Data Scientist", "Senior Data Scientist",
    "Data Analyst", "Business Intelligence Engineer"
]

locations = ["San Francisco", "New York", "Seattle", "Austin", "Remote", "Chicago"]

jobs = []
for job_id in range(1, 101):
    company_id = random.randint(1, 15)
    title = random.choice(titles)
    location = random.choice(locations)
    if "Staff" in title:
        salary = random.randint(200000, 350000)
    elif "Senior" in title:
        salary = random.randint(160000, 240000)
    elif "ML" in title or "AI" in title or "LLM" in title:
        salary = random.randint(170000, 280000)
    else:
        salary = random.randint(120000, 180000)
    days_ago = random.randint(1, 60)
    date_posted = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")
    jobs.append((job_id, company_id, title, location, salary, date_posted))

con.execute("DROP TABLE IF EXISTS jobs")
con.execute("""
    CREATE TABLE jobs (
        job_id INTEGER,
        company_id INTEGER,
        title VARCHAR,
        location VARCHAR,
        salary INTEGER,
        date_posted DATE
    )
""")
con.executemany("INSERT INTO jobs VALUES (?, ?, ?, ?, ?, ?)", jobs)

# ── SKILLS ─────────────────────────────────────────────────
skill_pool = [
    "Python", "SQL", "Spark", "Airflow", "dbt", "Snowflake",
    "Databricks", "AWS", "GCP", "Azure", "Docker", "Kubernetes",
    "Kafka", "Terraform", "pandas", "PySpark", "BigQuery",
    "Tableau", "LangChain", "LLM", "Machine Learning", "MLflow",
    "Redshift", "duckdb", "Polars", "RAG", "Vector Databases"
]

job_skills = []
skill_id = 1
for job_id in range(1, 101):
    num_skills = random.randint(4, 8)
    chosen = random.sample(skill_pool, num_skills)
    for skill in chosen:
        job_skills.append((skill_id, job_id, skill))
        skill_id += 1

con.execute("DROP TABLE IF EXISTS job_skills")
con.execute("""
    CREATE TABLE job_skills (
        skill_id INTEGER,
        job_id INTEGER,
        skill_name VARCHAR
    )
""")
con.executemany("INSERT INTO job_skills VALUES (?, ?, ?)", job_skills)

print("Database created: jobs.db")
print(f"  Companies: {len(companies)}")
print(f"  Jobs: {len(jobs)}")
print(f"  Skills: {len(job_skills)}")
con.close()