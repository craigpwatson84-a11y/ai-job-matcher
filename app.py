import os
import requests
import streamlit as st
from openai import OpenAI

# ⚠️ Keep these empty here! We will add the real keys in Streamlit later.
os.environ["OPENAI_API_KEY"] = ""
SERPAPI_KEY = ""

client = OpenAI()

def generate_cover_letter(base_cv, job_description):
    system_prompt = (
        "You are an expert career coach and copywriter. Your goal is to write a highly "
        "professional, natural-sounding cover letter. You will be provided with a candidate's "
        "base CV and a job description. Tailor the cover letter to highlight the skills from "
        "the CV that directly match the job requirements. Keep it concise, engaging, and human."
    )
    user_prompt = f"Base CV:\n{base_cv}\n\nJob Description:\n{job_description}"
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error generating cover letter: {e}"

def fetch_live_jobs(role, location):
    url = "https://serpapi.com/search"
    params = {
        "engine": "google_jobs",
        "q": role,
        "location": location,
        "hl": "en",
        "api_key": SERPAPI_KEY
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        jobs_data = response.json().get("jobs_results", [])
        
        results = []
        for job in jobs_data[:5]: 
            results.append({
                "title": job.get("title", "Unknown Title"),
                "company": job.get("company_name", "Unknown Company"),
                "location": job.get("location", "Unknown Location"),
                "description": job.get("description", "No description provided.")
            })
        return results
    except Exception as e:
        st.error(f"Failed to fetch jobs: {e}")
        return []

# --- UI Layout ---
st.set_page_config(page_title="AI Job Matcher", page_icon="💼", layout="wide")
st.title("💼 AI Job Matcher & Cover Letter Generator")

if "jobs" not in st.session_state:
    st.session_state.jobs = []

col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Your Profile")
    user_cv = st.text_area("Base CV", height=500, placeholder="Paste your full CV here...")

with col2:
    st.subheader("2. Find Live Jobs")
    
    search_col1, search_col2 = st.columns(2)
    with search_col1:
        job_role = st.text_input("Role (e.g., Python Developer)")
    with search_col2:
        job_loc = st.text_input("Location (e.g., London, UK)")
    
    if st.button("Search Google Jobs", use_container_width=True):
        if job_role and job_loc:
            with st.spinner("Scouring the web for open roles..."):
                st.session_state.jobs = fetch_live_jobs(job_role, job_loc)
        else:
            st.warning("Please enter both a role and location.")
            
    if st.session_state.jobs:
        st.markdown("### Top Matches")
        for i, job in enumerate(st.session_state.jobs):
            with st.expander(f"**{job['title']}** at {job['company']} ({job['location']})"):
                st.write(job['description'][:400] + "... *(Truncated)*") 
                
                if st.button("Write Cover Letter for this Job", key=f"gen_{i}", type="primary"):
                    if not user_cv:
                        st.error("Please paste your CV in Step 1 first!")
                    else:
                        with st.spinner(f"Tailoring letter for {job['company']}..."):
                            letter = generate_cover_letter(user_cv, job['description'])
                            st.success("Letter Generated!")
                            st.download_button("Download as TXT", letter, file_name=f"Cover_Letter_{job['company']}.txt", key=f"dl_{i}")
                            st.write(letter)
