import sys
from pathlib import Path
import streamlit as st
import pandas as pd
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent
ROOT = BASE_DIR
#ROOT = Path(R"D:\BBA\Semester 05\Introduction to Programming\Project\Final Output\sample_students.csv").resolve().parent.parent
#sys.path.insert(0, str(Path(R"D:\BBA\Semester 05\Introduction to Programming\Project\Final Output\sample_students.csv").resolve().parent))
from validation import validate_record
from data_cleaning import clean_record
from excel_manager import save_workbook
from analysis import summarize
from visualization import create_charts
st.set_page_config(page_title="EdX Data Cleaning & Reporting", layout="wide")
# Supabase database connection
supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"])

# Separate client for public applicant submissions
public_supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"])

# Choose portal
portal = st.radio(
    "Select Portal",
    ["Applicant Portal", "Admin Portal"],
    horizontal=True,
    key="portal_choice")

# Applicant Portal
if portal == "Applicant Portal":

    st.title("EdX Consultants | Student Application Portal")
    st.write("Please complete the form to submit your application.")

    with st.form("public_application_form"):
        c1, c2 = st.columns(2)

        with c1:
            name = st.text_input("Student Name")
            email = st.text_input("Email")
            phone = st.text_input("Phone")
            qualification = st.text_input("Qualification")

        with c2:
            country = st.text_input("Destination Country")
            university = st.text_input("University")
            course = st.text_input("Course")
            app_date = st.date_input("Application Date")
        submitted = st.form_submit_button("Submit Application")

    if submitted:
        new_record = {
            "student_name": name,
            "email": email,
            "phone": phone,
            "qualification": qualification,
            "destination_country": country,
            "university": university,
            "course": course,
            "application_status": "Pending",
            "counselor": "Not Assigned",
            "application_date": app_date.isoformat()}

        issues = validate_record(new_record)

        if issues:
            st.error("Please correct: " + "; ".join(issues))
        else:
            try:
                public_supabase.table("students").insert(
                    new_record
                ).execute()

                st.success("Application Submitted Successfully")
                st.info(
                    "Thank you! Your application has been received."
                )

            except Exception as e:
                st.error(f"Submission failed: {e}")
    # Stop applicants from accessing admin features
    st.stop()

# Admin login
if "supabase_access_token" not in st.session_state:
    st.sidebar.subheader("Admin Login")

    with st.sidebar.form("login_form"):
        login_email = st.text_input("Admin Email")
        login_password = st.text_input("Password", type="password")
        login_button = st.form_submit_button("Login")

    if login_button:
        try:
            response = supabase.auth.sign_in_with_password({
                "email": login_email,
                "password": login_password
            })

            st.session_state["supabase_access_token"] = response.session.access_token
            st.session_state["supabase_refresh_token"] = response.session.refresh_token
            st.rerun()

        except Exception as e:
            st.sidebar.error(f"Login failed: {e}")

    st.info("Please log in with your admin account to access the application.")
    st.stop()

# Restore authenticated session
supabase.auth.set_session(
    st.session_state["supabase_access_token"],
    st.session_state["supabase_refresh_token"])

# Display records saved in Supabase
st.subheader("Saved Student Records")

try:
    response = supabase.table("students").select("*").order(
        "created_at", desc=True
    ).execute()

    saved_records = response.data

    if saved_records:
        st.dataframe(
            pd.DataFrame(saved_records),
            use_container_width=True
        )
    else:
        st.info("No student records have been saved yet.")

except Exception as e:
    st.error(f"Could not load student records: {e}")

st.title("EdX Consultants | Student Data Cleaning & Reporting")
st.caption("CSC-109 semester project demonstration — synthetic data only")

with st.sidebar:
    st.header("Data input")
    uploaded = st.file_uploader("Upload student CSV", type=["csv"])
    use_sample = st.checkbox("Use included synthetic sample", value=True)

records = []
if uploaded is not None:
    records = pd.read_csv(uploaded).fillna("").to_dict(orient="records")
elif use_sample:
    sample = ROOT / "sample_students.csv"
    records = pd.read_csv(sample).fillna("").to_dict(orient="records")

st.subheader("Add a student application")
with st.form("student_form"):
    c1, c2 = st.columns(2)
    with c1:
        name = st.text_input("Student name")
        email = st.text_input("Email")
        phone = st.text_input("Phone")
        qualification = st.text_input("Qualification")
        country = st.text_input("Destination country")
    with c2:
        university = st.text_input("University")
        course = st.text_input("Course")
        status = st.selectbox("Application status", ["Pending", "In Progress", "Completed", "Rejected"])
        counselor = st.text_input("Counselor")
        app_date = st.date_input("Application date")
    submitted = st.form_submit_button("Add application")

if submitted:
    new_record = {
        "student_name": name,
        "email": email,
        "phone": phone,
        "qualification": qualification,
        "destination_country": country,
        "university": university,
        "course": course,
        "application_status": status,
        "counselor": counselor,
        "application_date": app_date.isoformat()
    }

    issues = validate_record(new_record)

    if issues:
        st.error("Application not saved: " + "; ".join(issues))
    else:
        try:
            supabase.table("students").insert(new_record).execute()
            records.append(new_record)
            st.success("Student application saved successfully in Supabase!")

        except Exception as e:
            st.error(f"Database saving failed: {e}")

if records:
    original, cleaned, rejected, log = [], [], [], []
    seen = set()
    for record in records:
        issues = validate_record(record)
        key = (str(record.get("email","")).strip().lower(),
               str(record.get("university","")).strip().lower(),
               str(record.get("course","")).strip().lower())
        if not issues and key in seen:
            issues.append("Possible duplicate (email + university + course)")
        if issues:
            rejected.append({**record, "rejection_reason": "; ".join(issues)})
            log.append({"email": record.get("email",""), "result": "Rejected", "details": "; ".join(issues)})
        else:
            seen.add(key); original.append(record); cleaned.append(clean_record(record))
            log.append({"email": record.get("email",""), "result": "Accepted", "details": "Validated and standardized"})
    st.subheader("Processing results")
    a,b,c = st.columns(3)
    a.metric("Input records", len(records)); b.metric("Accepted", len(cleaned)); c.metric("Rejected", len(rejected))
    st.dataframe(pd.DataFrame(cleaned), use_container_width=True)
    if st.button("Save Excel workbook and charts"):
        try:
            path = save_workbook(original, cleaned, rejected, log, ROOT/"output"/"EdX_Student_Data.xlsx")
            charts = create_charts(cleaned, ROOT/"output"/"charts")
            st.success(f"Workbook saved: {path}")
            for chart in charts:
                st.image(str(chart), caption=chart.name)
        except PermissionError:
            st.error("Close the Excel workbook if it is open, then try again.")
        except Exception as exc:
            st.error(f"Processing could not be completed: {exc}")
    if cleaned:
        st.subheader("Business Summary")
        st.json(summarize(cleaned))
else:
    st.info("Upload a CSV or enable the synthetic sample to begin.")

