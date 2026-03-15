import streamlit as st
import duckdb
import anthropic
import os

# Load secrets
# Load secrets (works locally and on Streamlit Cloud)
try:
    os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]
except Exception:
    pass  # use local env variable instead

st.set_page_config(
    page_title="Text-to-SQL Job Market Chatbot",
    page_icon="🗄️",
    layout="centered"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.main .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 800px; }

.hero {
    background: linear-gradient(135deg, #0f172a 0%, #1a1f35 50%, #0f2744 100%);
    border-radius: 16px; padding: 2rem; margin-bottom: 1.5rem;
    border: 1px solid #1e3a5f;
}
.hero h1 { color: #f8fafc; font-size: 1.8rem; font-weight: 700; margin: 0 0 0.5rem 0; }
.hero h1 span { color: #60a5fa; }
.hero p { color: #94a3b8; font-size: 0.9rem; margin: 0; }

.schema-box {
    background: #f8fafc; border: 1px solid #e2e8f0;
    border-radius: 10px; padding: 1rem 1.25rem; margin-bottom: 1.5rem;
    font-size: 0.78rem; font-family: 'DM Mono', monospace; color: #475569;
}
.schema-title { font-weight: 700; color: #0f172a; margin-bottom: 0.5rem; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; }

.example-queries { margin-bottom: 1.5rem; }
.example-title { font-size: 0.75rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; margin-bottom: 0.5rem; }
.example-chip {
    display: inline-block; background: #eff6ff; border: 1px solid #bfdbfe;
    color: #1d4ed8; padding: 4px 12px; border-radius: 20px;
    font-size: 0.78rem; margin: 3px; cursor: pointer;
    font-family: 'DM Mono', monospace;
}

.sql-box {
    background: #0f172a; color: #60a5fa; border-radius: 10px;
    padding: 1rem 1.25rem; font-family: 'DM Mono', monospace;
    font-size: 0.8rem; line-height: 1.6; margin: 0.5rem 0;
    border-left: 3px solid #3b82f6;
}
.result-box {
    background: #f8fafc; border: 1px solid #e2e8f0;
    border-radius: 0 10px 10px 0; border-left: 3px solid #10b981;
    padding: 1rem; margin: 0.5rem 0;
}
.insight-box {
    background: #f0fdf4; border: 1px solid #bbf7d0;
    border-radius: 10px; padding: 1rem 1.25rem; margin-top: 0.5rem;
    font-size: 0.85rem; line-height: 1.7; color: #1e293b;
}
.section-label {
    font-size: 0.7rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.1em; color: #64748b; margin: 1rem 0 0.3rem 0;
}
</style>
""", unsafe_allow_html=True)

# HERO
st.markdown("""
<div class="hero">
    <h1>🗄️ <span>Text-to-SQL</span> Job Market Chatbot</h1>
    <p>Ask any question about the job market in plain English. Claude AI converts it to SQL, runs it against a real database, and explains what it found.</p>
</div>
""", unsafe_allow_html=True)

# SCHEMA
st.markdown("""
<div class="schema-box">
    <div class="schema-title">📋 Database Schema</div>
    companies(company_id, name, industry, size) &nbsp;|&nbsp;
    jobs(job_id, company_id, title, location, salary, date_posted) &nbsp;|&nbsp;
    job_skills(skill_id, job_id, skill_name)
</div>
""", unsafe_allow_html=True)

# EXAMPLE QUERIES
st.markdown("""
<div class="example-queries">
    <div class="example-title">💡 Try asking</div>
    <span class="example-chip">Which companies pay the most?</span>
    <span class="example-chip">Top skills for AI Engineer roles</span>
    <span class="example-chip">Average salary by job title</span>
    <span class="example-chip">Remote jobs over $200k</span>
    <span class="example-chip">Which industries hire the most?</span>
    <span class="example-chip">Jobs requiring both dbt and Snowflake</span>
</div>
""", unsafe_allow_html=True)

# Chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"], unsafe_allow_html=True)

# Input
if question := st.chat_input("Ask anything about the job market..."):

    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Generating SQL..."):

            # Build schema context
            schema = """
Database schema:
- companies(company_id INT, name VARCHAR, industry VARCHAR, size VARCHAR)
- jobs(job_id INT, company_id INT, title VARCHAR, location VARCHAR, salary INT, date_posted DATE)
- job_skills(skill_id INT, job_id INT, skill_name VARCHAR)

Sample values:
- industries: Technology, Fintech, AI, Data Infrastructure, Analytics
- sizes: Enterprise, Mid-size, Startup
- titles: Data Engineer, Senior Data Engineer, Analytics Engineer, ML Engineer, AI Engineer, LLM Engineer
- locations: San Francisco, New York, Seattle, Austin, Remote, Chicago
- skills: Python, SQL, Spark, Airflow, dbt, Snowflake, Databricks, AWS, GCP, Azure, Docker, LangChain, LLM
"""

            prompt = f"""You are a SQL expert. Convert the user's question into a DuckDB SQL query.

{schema}

User question: {question}

Rules:
- Write valid DuckDB SQL only
- Use JOINs when needed
- For skill questions, join job_skills on job_id
- Always include meaningful column aliases
- Limit results to 20 rows max
- Return ONLY the SQL query, no explanation, no markdown, no backticks
"""

            client = anthropic.Anthropic()
            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=512,
                messages=[{"role": "user", "content": prompt}]
            )
            sql = response.content[0].text.strip()

            # Run SQL
            try:
                con = duckdb.connect('jobs.db')
                result = con.execute(sql).df()
                con.close()

                # Get AI insight
                insight_prompt = f"""The user asked: "{question}"

SQL query run:
{sql}

Results ({len(result)} rows):
{result.to_string(index=False)}

Give a 2-3 sentence plain English insight about what this data shows. Be direct and specific. No fluff."""

                insight_response = client.messages.create(
                    model="claude-opus-4-5",
                    max_tokens=300,
                    messages=[{"role": "user", "content": insight_prompt}]
                )
                insight = insight_response.content[0].text.strip()

                output = f"""
<div class="section-label">Generated SQL</div>
<div class="sql-box">{sql}</div>
<div class="section-label">Results — {len(result)} rows</div>
"""
                st.markdown(output, unsafe_allow_html=True)
                st.dataframe(result, use_container_width=True)
                st.markdown(f'<div class="insight-box">💡 {insight}</div>', unsafe_allow_html=True)

                full_output = output + f"\n\n💡 {insight}"
                st.session_state.messages.append({"role": "assistant", "content": full_output})

            except Exception as e:
                error_msg = f"SQL Error: {e}\n\nGenerated SQL was:\n{sql}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})