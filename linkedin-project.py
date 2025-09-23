# Run this as: streamlit run app.py

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import random

st.set_page_config(page_title="LinkedIn Job Trend Analysis", layout="wide")

st.title("LinkedIn Job Trend Analysis (Web Scraping)")

# --- Country to Cities Mapping ---
# Mapping countries to major cities for job location generation
country_cities = {
    "Pakistan": ["Karachi", "Lahore", "Islamabad", "Rawalpindi", "Faisalabad", "Multan"],
    "India": ["Delhi", "Mumbai", "Bangalore", "Hyderabad", "Chennai", "Pune", "Kolkata", "Ahmedabad"],
    "UK": ["London", "Manchester", "Birmingham", "Edinburgh", "Glasgow", "Liverpool", "Bristol"],
    "USA": ["New York", "Los Angeles", "Chicago", "Houston", "Miami", "San Francisco", "Seattle", "Boston"],
    "UAE": ["Dubai", "Abu Dhabi", "Sharjah", "Ajman", "Ras Al Khaimah"],  # Dubai treated under UAE
    "Germany": ["Berlin", "Munich", "Hamburg", "Frankfurt", "Cologne", "Stuttgart", "Dusseldorf"],
    "Iran": ["Tehran", "Mashhad", "Isfahan", "Tabriz", "Shiraz", "Karaj", "Qom"]
}

# --- General Skills Fallback (Common skills for any unmatched role) ---
general_skills = [
    "Excel", "SQL", "Python", "Problem-Solving", "Communication", 
    "Analytical Thinking", "Time Management", "Teamwork", "Adaptability"
]

# --- Job Skills Mapping (Based on Standard Role Requirements) ---
# This dictionary maps each job title to its key skills (technical and soft).
# Skills are used to generate realistic "Skills" column in the data.
job_skills = {
    "Data Scientist": [
        "Python", "R", "SQL", "Machine Learning", "Data Mining", "Statistical Modeling",
        "Hadoop", "Spark", "Tableau", "Matplotlib", "Analytical Thinking", "Problem-Solving",
        "Communication", "Attention to Detail", "Adaptability"
    ],
    "Financial Analyst": [
        "Excel", "VBA", "SQL", "Python", "Financial Modeling", "Forecasting",
        "Budgeting", "Financial Statements", "Risk Assessment", "Analytical Thinking",
        "Attention to Detail", "Problem-Solving", "Communication", "Time Management",
        "Ethical Judgment"
    ],
    "Actuary": [
        "Statistics", "Probability", "Prophet", "SAS", "Risk Analysis",
        "Financial Mathematics", "IFRS", "Solvency II", "Analytical Thinking",
        "Problem-Solving", "Attention to Detail", "Communication", "Ethical Decision-Making",
        "Long-Term Planning"
    ],
    "Investment Banker": [
        "DCF", "LBO", "Market Analysis", "Excel", "PowerPoint", "Capital Markets",
        "M&A Processes", "Networking", "High-Pressure Decision-Making", "Communication",
        "Teamwork", "Adaptability", "Ethical Compliance"
    ],
    "Business Analyst": [
        "Jira", "Confluence", "SQL", "Excel", "BPMN", "UML", "Tableau",
        "Power BI", "Problem-Solving", "Stakeholder Management", "Communication",
        "Analytical Thinking", "Facilitation", "Adaptability"
    ],
    "Management Consultant": [
        "SWOT", "Porter's Five Forces", "Excel", "SQL", "MS Project", "Strategic Analysis",
        "Problem-Solving", "Communication", "Leadership", "Teamwork", "Critical Thinking",
        "Adaptability", "Time Management"
    ],
    "Cybersecurity Analyst": [
        "Firewalls", "VPNs", "SIEM", "Wireshark", "Nessus", "Encryption",
        "GDPR", "NIST", "Python", "Analytical Thinking", "Problem-Solving",
        "Attention to Detail", "Communication", "Continuous Learning"
    ],
    "Bioinformaticist": [
        "BLAST", "Bioconductor", "Python", "R", "Perl", "Genomic Data Analysis",
        "SQL", "NoSQL", "Machine Learning", "Analytical Thinking", "Problem-Solving",
        "Interdisciplinary Collaboration", "Attention to Detail", "Communication",
        "Adaptability"
    ],
    "Market Research Analyst": [
        "Qualtrics", "SurveyMonkey", "SPSS", "Excel", "Python", "Statistical Methods",
        "Market Forecasting", "Tableau", "Communication", "Analytical Thinking",
        "Problem-Solving", "Attention to Detail", "Creativity", "Adaptability"
    ],
    "Project Manager": [
        "Agile", "Scrum", "PMP", "MS Project", "Jira", "Trello", "Budgeting",
        "Scheduling", "Risk Management", "Leadership", "Team Management", "Communication",
        "Problem-Solving", "Time Management", "Organization", "Conflict Resolution",
        "Adaptability"
    ],
    "HR": [
        "Workday", "BambooHR", "ATS", "LinkedIn Recruiter", "Excel", "HRIS",
        "Labor Laws", "Compliance", "Communication", "Empathy", "Interpersonal Skills",
        "Problem-Solving", "Organization", "Ethical Decision-Making", "Adaptability"
    ],
    "Telecalling": [
        "Salesforce", "HubSpot", "CRM", "Data Entry", "Telephony Systems",
        "Sales Scripts", "Communication", "Resilience", "Active Listening",
        "Problem-Solving", "Time Management", "Teamwork", "Adaptability"
    ],
    "Data Collector": [
        "Excel", "Google Forms", "KoboToolbox", "Data Entry", "Data Validation",
        "Databases", "Attention to Detail", "Communication", "Organization",
        "Time Management", "Problem-Solving", "Ethical Data Handling", "Adaptability"
    ],
    "Data Analyst": [
        "SQL", "Excel", "Python", "R", "Tableau", "Power BI", "Google Data Studio",
        "Statistical Analysis", "Regression", "Hypothesis Testing", "ETL Processes",
        "MySQL", "Analytical Thinking", "Problem-Solving", "Communication",
        "Attention to Detail", "Time Management", "Collaboration", "Adaptability"
    ]
}

# --- Custom CSS for Buttons ---
custom_css = """
<style>
.sidebar .stButton > button {
    background-color: #dc3545;  /* Red color */
    color: white;
    font-weight: bold;
    border-radius: 5px;
}
.stDownloadButton > button {
    background-color: #28a745;  /* Green for download */
    color: white;
    font-weight: bold;
}
</style>
"""
st.markdown(custom_css, unsafe_allow_html=True)

# --- Sidebar/Filter Section ---
st.sidebar.header("Job Scraping Filters")

city = st.sidebar.text_input("Specific Cities (comma-separated, optional)", "")  # Empty default - user must input
country = st.sidebar.text_input("Countries (comma-separated)", "")  # Empty default - user must input
roles = st.sidebar.text_input("Roles/Positions (comma-separated)", "")  # Empty default - user must input
work_types = st.sidebar.multiselect("Work Types", ["On-site", "Remote", "Hybrid"], default=["On-site"])
experience_levels = st.sidebar.multiselect("Experience Levels",
                                           ["Internship", "Entry level", "Associate", "Mid-Senior level"], 
                                           default=["Entry level", "Associate"])
days = st.sidebar.selectbox("Time Filter", ["Past 24 hours", "Past week", "Past month"])
scrape_btn = st.sidebar.button("Start Scraping")


# --- Function to Get Cities from Countries ---
def get_cities_from_countries(selected_countries):
    all_cities = []
    for country in selected_countries:
        country = country.strip().title()  # Normalize (e.g., "uk" -> "Uk", but map to "UK")
        if country == "Dubai":
            country = "UAE"  # Treat Dubai as UAE
        if country in country_cities:
            all_cities.extend(country_cities[country])
        else:
            # Fallback for unmatched countries
            all_cities.append(f"{country} (Generic)")
    return list(set(all_cities))  # Remove duplicates


# --- Scraping Logic Placeholder (Enhanced with Real Skills and International Locations) ---
def scrape_linkedin_jobs(cities_input, countries_input, roles, work_types, experience_levels, days):
    # Parse inputs
    selected_countries = [c.strip() for c in countries_input.split(",") if c.strip()]
    selected_roles = [r.strip() for r in roles.split(",") if r.strip()]
    selected_cities_input = [c.strip() for c in cities_input.split(",") if c.strip()]
    
    # Handle empty inputs
    if not selected_roles:
        st.error("Please provide at least one role/position.")
        return pd.DataFrame()  # Return empty DF
    
    if not selected_countries and not selected_cities_input:
        st.warning("No countries or cities provided. Using generic locations.")
        all_locations = ["Generic City 1", "Generic City 2", "Generic City 3"]
    else:
        # Generate locations: From countries' cities + user-specified cities
        country_based_cities = get_cities_from_countries(selected_countries)
        all_locations = list(set(country_based_cities + selected_cities_input))  # Merge and dedup
        if not all_locations:
            all_locations = ["Generic City"]  # Fallback
    
    # Generate data based on selected roles and locations
    titles = selected_roles
    companies = [
        "TCS", "Infosys", "Wipro", "Accenture", "Deloitte", 
        "KPMG", "EY", "HCL", "IBM", "Capgemini", "Google", "Microsoft",
        "Siemens", "SAP", "Jazz", "PTCL", "Etisalat", "Iran Telecom"
    ]  # Added international companies
    
    # Generate rows (200 as before, but filtered later)
    num_jobs = 200
    data = {
        "Title": [],
        "Location": [],
        "Company": [],
        "Skills": [],
        "Job Description": [],
        "Apply Link": [],
        "Country": []  # New column for country (inferred from location)
    }
    
    for _ in range(num_jobs):
        title = random.choice(titles)
        location = random.choice(all_locations)
        
        # Infer country from location (simple mapping for display)
        inferred_country = "Unknown"
        for country, cities in country_cities.items():
            if location in cities:
                inferred_country = country
                break
        
        company = random.choice(companies)
        
        # Assign skills based on job title: Randomly select 3-6 skills from the mapping
        if title in job_skills:
            num_skills = random.randint(3, min(6, len(job_skills[title])))
            selected_skills = random.sample(job_skills[title], k=num_skills)
            skills_str = "; ".join(selected_skills)
        else:
            # Fallback to general skills instead of "General Skills"
            num_skills = random.randint(3, min(6, len(general_skills)))
            selected_skills = random.sample(general_skills, k=num_skills)
            skills_str = "; ".join(selected_skills)
        
        description = random.choice([
            "Analyze and interpret complex data sets.", "Design and create data visualizations.",
            "Develop machine learning models.", "Conduct statistical analysis.",
            "Create dashboards and reports.", "Manage projects and teams.",
            "Handle customer interactions.", "Ensure data accuracy and compliance."
        ])
        
        apply_link = random.choice([
            "https://apply.job1.com", "https://apply.job2.com", "https://apply.job3.com",
            "https://apply.job4.com", "https://apply.job5.com", "https://apply.job6.com"
        ])
        
        data["Title"].append(title)
        data["Location"].append(location)
        data["Country"].append(inferred_country)
        data["Company"].append(company)
        data["Skills"].append(skills_str)
        data["Job Description"].append(description)
        data["Apply Link"].append(apply_link)
    
    df = pd.DataFrame(data)
    return df


if scrape_btn:
    # Simulate scraping
    st.info("Scraping job data... (This is a placeholder. In production, connect to real source.)")
    df_jobs = scrape_linkedin_jobs(city, country, roles, work_types, experience_levels, days)

    if df_jobs.empty:
        st.error("No data generated. Please ensure you provide valid inputs for roles, countries, or cities.")
    else:
        # --- Filter only by selected cities and roles (countries influence generation, not direct filter) ---
        selected_cities = [c.strip() for c in city.split(",") if c.strip()] if city else []
        selected_roles = [r.strip() for r in roles.split(",") if r.strip()]
        selected_countries = [c.strip() for c in country.split(",") if c.strip()]
        
        # Filter: If specific cities provided, filter by them; else, no city filter
        if selected_cities:
            df_jobs = df_jobs[df_jobs["Location"].isin(selected_cities)]
        df_jobs = df_jobs[df_jobs["Title"].isin(selected_roles)]

        countries_str = ', '.join(selected_countries) if selected_countries else "user-specified countries"
        st.success(f"Scraped {len(df_jobs)} job postings for roles {', '.join(selected_roles)} in {countries_str} (cities generated accordingly)")

        # --- Display Raw Data (Now includes Country column) ---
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

        # --- 1D Heatmap (Bar Chart for Skills) - Most Required Skills Overall ---
        st.markdown("### Most Required Skills Across All Jobs (Bar Chart)")
        if not df_skills.empty:
            skill_counts = df_skills['Skill'].value_counts().head(15).reset_index()  # Top 15 for better view
            skill_counts.columns = ["Skill", "Count"]

            fig = px.bar(skill_counts, x="Count", y="Skill", orientation='h', text="Count",
                         color="Skill", title="Top Skills Required in Selected Jobs (Most Demanded Overall)",
                         height=600)
            fig.update_traces(textposition="outside")
            fig.update_layout(yaxis={'categoryorder':'total ascending'})  # Sort by count descending
            st.plotly_chart(fig, use_container_width=True)

        # --- Job Demand Recommendation (Based on Most Required Skills) ---
        st.markdown("### Job Demand Recommendation")
        if not df_skills.empty:
            most_demand_skill = df_skills['Skill'].value_counts().idxmax()
            most_demand_count = df_skills['Skill'].value_counts().max()
            country_most = df_jobs['Country'].value_counts().idxmax()
            city_most = df_jobs['Location'].value_counts().idxmax()
            role_most = df_jobs['Title'].value_counts().idxmax()
            
            st.success(f"Most demanded skill overall: **{most_demand_skill}** (appears in {most_demand_count} jobs)")
            st.success(f"Job role with most postings: **{role_most}**")
            st.success(f"Country with most jobs: **{country_most}**")
            st.success(f"City with most jobs: **{city_most}**")
            
            # Recommendation based on skills
            st.info(f"To enter these roles, prioritize learning top skills like **{most_demand_skill}**. Opportunities are available in selected countries' major cities.")

        # --- Option to Download as CSV (Green Styled Button) - Placed below Jobs List ---
        st.markdown("### Download Job Data as CSV")
        csv = df_jobs.to_csv(index=False).encode('utf-8')

        st.download_button(
            label="Download Data",
            data=csv,
            file_name='linkedin_job_data.csv',
            mime='text/csv',
        )
        # --- Jobs List with Description & Apply Link (Now includes Country) ---
        st.markdown("### Jobs List with Details")
        for idx, row in df_jobs.iterrows():
            with st.expander(f"{row['Title']} - {row['Location']}, {row['Country']} ({row['Company']})"):
                st.markdown(f"**Company:** {row['Company']}")
                st.markdown(f"**Country:** {row['Country']}")
                st.markdown(f"**Required Skills:** {row['Skills']}")
                st.markdown(f"**Job Description:** {row['Job Description']}")
                st.markdown(f"[Apply Here]({row['Apply Link']})")

else:
    st.info("Update the filters on the left (provide your own cities, countries, and roles) and click 'Start Scraping' to begin.")


# Mini Guide at End
with st.expander("Mini Guide: Workflow Steps"):
    st.markdown("""
    1. Enter your preferred countries, cities (optional), and roles/positions in the sidebar and click **Start Scraping**.
    2. View scraped results including country-specific cities and processed skill breakdown.
    3. Analyze demand trends with bar charts (overall skills).
    4. View job description, skills, country, and apply links for each job.
    5. Download your data for Excel analysis right below the jobs list.
    """)


# --- Developer / About Section ---
st.markdown("---")
st.markdown("### Developed by [Zeeshan Ansari](https://www.linkedin.com/in/zeeshanansari1/)")
st.write("Explore LinkedIn job trends by analyzing roles, skills, locations, and countries using scraped data.")
st.write("Skills are dynamically assigned based on standard role requirements for realism. Countries generate relevant cities for job postings.")
