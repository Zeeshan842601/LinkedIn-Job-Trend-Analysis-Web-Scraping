# Run this as: streamlit run app.py

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="LinkedIn Job Trend Analysis", layout="wide")

st.title("LinkedIn Job Trend Analysis (Web Scraping)")

# --- Sidebar/Filter Section ---
st.sidebar.header("Job Scraping Filters")

city = st.sidebar.text_input("Cities (comma-separated)", "Delhi, Mumbai, Bangalore")
country = st.sidebar.text_input("States/Countries (comma-separated)", "India")
roles = st.sidebar.text_input("Roles/Positions (comma-separated)", "Data Analyst, Data Scientist")
work_types = st.sidebar.multiselect("Work Types", ["On-site", "Remote", "Hybrid"], default=["On-site"])
experience_levels = st.sidebar.multiselect("Experience Levels",
                                           ["Internship", "Entry level", "Associate", "Mid-Senior level"], default=["Entry level", "Associate"])
days = st.sidebar.selectbox("Time Filter", ["Past 24 hours", "Past week", "Past month"])
scrape_btn = st.sidebar.button("Start Scraping")


# --- Scraping Logic Placeholder ---
def scrape_linkedin_jobs(cities, countries, roles, work_types, experience_levels, days):
    # Simulated scraped data including job description and apply link
    data = {
        "Title": np.random.choice([
            "Data Analyst", "Business Analyst", "Data Scientist", "BI Developer"
        ], 100),
        "Location": np.random.choice([
            "Delhi", "Mumbai", "Bangalore"
        ], 100),
        "Skills": np.random.choice([
            "Python;SQL;Excel", "Power BI;Tableau;Data Visualization",
            "Machine Learning;Deep Learning;Python", "MS Excel;SQL;Communication",
            "Statistics;Python;Pandas"
        ], 100),
        "Job Description": np.random.choice([
            "Analyze and interpret complex data sets.", "Design and create data visualizations.",
            "Develop machine learning models.", "Conduct statistical analysis.",
            "Create dashboards and reports."
        ], 100),
        "Apply Link": np.random.choice([
            "https://apply.job1.com", "https://apply.job2.com", "https://apply.job3.com",
            "https://apply.job4.com", "https://apply.job5.com"
        ], 100),
    }
    df = pd.DataFrame(data)
    return df


if scrape_btn:
    # Simulate scraping
    st.info("Scraping job data... (This is a placeholder. In production, connect to real source.)")
    df_jobs = scrape_linkedin_jobs(city, country, roles, work_types, experience_levels, days)
    st.success(f"Scraped {len(df_jobs)} job postings.")

    # --- Display Raw Data ---
    with st.expander("View Raw Scraped Data"):
        st.dataframe(df_jobs)

    # --- Data Cleaning: Parse Skills ---
    def explode_skills(df):
        df2 = df.copy()
        df2 = df2.assign(Skill=df2["Skills"].str.split(";"))
        df2 = df2.explode("Skill")
        df2['Skill'] = df2['Skill'].str.strip()
        return df2

    df_skills = explode_skills(df_jobs)

    # --- Heatmap: Top 10 Skills by City ---
    top_skills = df_skills.groupby('Skill').size().sort_values(ascending=False).head(10).index.tolist()
    df_top = df_skills[df_skills['Skill'].isin(top_skills)]
    pivot = pd.pivot_table(df_top, index="Skill", columns="Location", values="Title", aggfunc="count", fill_value=0)

    st.markdown("### Heatmap: Top 10 Skills by City")
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.heatmap(pivot, annot=True, fmt="d", cmap="YlGnBu", ax=ax)
    st.pyplot(fig)

    # --- Skill vs Role Matrix ---
    st.markdown("### Skill vs Role Matrix")
    matrix = pd.crosstab(df_skills['Skill'], df_skills['Title'])
    st.dataframe(matrix)

    # --- Job Demand Recommendation ---
    st.markdown("### Job Demand Recommendation")
    most_demand = df_skills['Skill'].value_counts().idxmax()
    city_most = df_skills['Location'].value_counts().idxmax()
    st.success(f"Most demanded skill: **{most_demand}**")
    st.success(f"City with most jobs: **{city_most}**")

    # --- Jobs List with Description & Apply Link ---
    st.markdown("### Jobs List with Details")
    for idx, row in df_jobs.iterrows():
        with st.expander(f"{row['Title']} - {row['Location']}"):
            st.markdown(f"**Job Description:** {row['Job Description']}")
            st.markdown(f"[Apply Here]({row['Apply Link']})")

    # --- Option to Download as CSV ---
    csv = df_jobs.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Job Data as CSV",
        data=csv,
        file_name='linkedin_job_data.csv',
        mime='text/csv',
    )

else:
    st.info("Update the filters on the left and click 'Start Scraping' to begin.")


# Mini Guide at End
with st.expander("Mini Guide: Workflow Steps"):
    st.markdown("""
    1. Adjust filters (cities, roles, types) and click **Start Scraping**.
    2. View scraped results and processed skill breakdown.
    3. Analyze demand trends with heatmaps and skill-role matrix.
    4. View job description and apply links for each job.
    5. Download your data for Excel analysis.
    """)
