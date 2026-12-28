import secrets
import string
from datetime import date, datetime
from pathlib import Path

import pandas as pd
import streamlit as st
from supabase import create_client

# 1. PAGE CONFIGURATION
st.set_page_config(
    page_title="EdX Consultants | Student Management",
    page_icon="🎓",
    layout="wide")

st.title("EdX Consultants")
st.caption("Student Application Management System")

# 2. SUPABASE CONNECTION
supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"])

# Separate client for public applicant submissions
public_supabase = create_client(
    st.secrets["SUPABASE_URL"],
    st.secrets["SUPABASE_KEY"]
)


# --------------------------------------------------
# 3. HELPER FUNCTIONS
# --------------------------------------------------

def generate_application_number():
    """Generate an application number such as ABCD-1234."""
    letters = "".join(
        secrets.choice(string.ascii_uppercase)
        for _ in range(4)
    )

    digits = "".join(
        secrets.choice(string.digits)
        for _ in range(4)
    )

    return f"{letters}-{digits}"


def parse_optional_date(value, field_name):
    """Convert a YYYY-MM-DD date into a database-compatible date."""
    value = value.strip()

    if not value:
        return None

    try:
        return datetime.strptime(value, "%Y-%m-%d").date().isoformat()
    except ValueError:
        raise ValueError(
            f"{field_name} must use YYYY-MM-DD format."
        )


def render_application_form(client, admin_mode=False):
    """Display the same application form in both portals."""

    st.subheader("Student Application Form")
    st.write("Fields marked with * are required.")

    with st.form(
        "admin_application_form" if admin_mode
        else "public_application_form"
    ):

        # PERSONAL INFORMATION
        st.markdown("### 1. Personal Information")

        c1, c2, c3 = st.columns(3)

        with c1:
            first_name = st.text_input("First Name *")
            gender = st.selectbox(
                "Gender",
                ["Select", "Male", "Female", "Other"]
            )

        with c2:
            family_name = st.text_input("Family Name *")
            contact = st.text_input("Student Contact Number *")

        with c3:
            email = st.text_input("Student Email ID *")
            dob = st.text_input(
                "Date of Birth",
                placeholder="YYYY-MM-DD"
            )

        # EDUCATION INFORMATION
        st.markdown("### 2. Education and Course Information")

        c1, c2 = st.columns(2)

        with c1:
            qualification = st.text_input(
                "Student Qualification *"
            )

            course = st.text_input(
                "Course Applied For *"
            )

            course_level = st.selectbox(
                "Course Level *",
                [
                    "Select",
                    "Foundation",
                    "UG",
                    "PGD",
                    "Top-up",
                    "PG",
                    "PhD",
                    "Other"
                ]
            )

        with c2:
            university = st.text_input("University *")
            country = st.text_input("Country *")

            source = st.selectbox(
                "Source",
                [
                    "Select",
                    "Event",
                    "Expo",
                    "Walk-in",
                    "Subagent",
                    "Reference",
                    "Website",
                    "Social Media",
                    "Other"
                ]
            )

        # APPLICATION DATES
        st.markdown("### 3. Application and Documentation Dates")
        st.caption("Enter dates in YYYY-MM-DD format. These dates are optional.")

        c1, c2 = st.columns(2)

        with c1:
            application_sent = st.text_input(
                "Date Application Sent",
                placeholder="YYYY-MM-DD"
            )

            bank_started = st.text_input(
                "Date Bank Statement Started",
                placeholder="YYYY-MM-DD"
            )

            bank_matured = st.text_input(
                "Date Bank Statement Matured",
                placeholder="YYYY-MM-DD"
            )

            medical_booked = st.text_input(
                "Date TB / Medical Test Booked",
                placeholder="YYYY-MM-DD"
            )

        with c2:
            offer_received = st.text_input(
                "Date CAS / CoE / Final Offer Received",
                placeholder="YYYY-MM-DD"
            )

            visa_launched = st.text_input(
                "Date Visa Application Launched",
                placeholder="YYYY-MM-DD"
            )

            current_status_date = st.text_input(
                "Current Status Date",
                placeholder="YYYY-MM-DD"
            )

            processing_fee = st.selectbox(
                "Processing Fee Status",
                [
                    "Select",
                    "Pending",
                    "Paid",
                    "Waived",
                    "Not Applicable",
                    "Other"
                ]
            )

        # FINANCIAL INFORMATION
        st.markdown("### 4. Financial Information")
        st.caption("Enter amounts with their currencies, for example GBP 12,000 or US$ 5,000.")

        c1, c2, c3 = st.columns(3)

        with c1:
            tuition_fee = st.text_input("Total Tuition Fee")

        with c2:
            scholarship = st.text_input("Scholarship")

        with c3:
            tuition_paid = st.text_input("Tuition Fee Paid")

        # STATUS AND STAFF INFORMATION
        st.markdown("### 5. Status and Staff Information")

        current_status_comments = st.text_area(
            "Current Status Comments"
        )

        c1, c2 = st.columns(2)

        with c1:
            counselor = st.text_input(
                "Counselor (Initially Counselled By)"
            )

            office = st.text_input("Office")

        with c2:
            agent = st.text_input(
                "Agent for Non-Panel Applications"
            )

        if admin_mode:
            application_status = st.selectbox(
                "Application Status",
                ["Pending", "In Progress", "Completed", "Rejected"]
            )
        else:
            application_status = "Pending"

        submitted = st.form_submit_button(
            "Submit Application",
            use_container_width=True
        )

    # PROCESS SUBMISSION
    if submitted:

        # Required field validation
        required_fields = {
            "First Name": first_name,
            "Family Name": family_name,
            "Contact Number": contact,
            "Email": email,
            "Qualification": qualification,
            "Course": course,
            "University": university,
            "Country": country
        }

        missing_fields = [
            field for field, value in required_fields.items()
            if not value.strip()
        ]

        if gender == "Select":
            missing_fields.append("Gender")

        if course_level == "Select":
            missing_fields.append("Course Level")

        if missing_fields:
            st.error(
                "Please complete these required fields: "
                + ", ".join(missing_fields)
            )
            return

        # Basic email validation
        if "@" not in email or "." not in email.split("@")[-1]:
            st.error("Please enter a valid email address.")
            return

        try:
            # Convert optional dates
            dob_value = parse_optional_date(dob, "Date of Birth")
            application_sent_value = parse_optional_date(
                application_sent, "Date Application Sent"
            )
            bank_started_value = parse_optional_date(
                bank_started, "Date Bank Statement Started"
            )
            bank_matured_value = parse_optional_date(
                bank_matured, "Date Bank Statement Matured"
            )
            medical_booked_value = parse_optional_date(
                medical_booked, "Date TB / Medical Test Booked"
            )
            offer_received_value = parse_optional_date(
                offer_received, "Date CAS / CoE / Final Offer Received"
            )
            visa_launched_value = parse_optional_date(
                visa_launched, "Date Visa Application Launched"
            )
            current_status_date_value = parse_optional_date(
                current_status_date, "Current Status Date"
            )

        except ValueError as error:
            st.error(str(error))
            return

        # Generate application number only when saving
        application_number = generate_application_number()

        # Prepare database record
        new_record = {
            "application_number": application_number,

            "first_name": first_name.strip(),
            "family_name": family_name.strip(),
            "student_name": (
                first_name.strip() + " " + family_name.strip()
            ),
            "gender": gender,

            "student_contact_number": contact.strip(),
            "phone": contact.strip(),

            "student_email_id": email.strip(),
            "email": email.strip(),

            "dob": dob_value,

            "student_qualification": qualification.strip(),
            "qualification": qualification.strip(),

            "course_applied_for": course.strip(),
            "course": course.strip(),
            "course_level": course_level,

            "university": university.strip(),
            "country": country.strip(),
            "destination_country": country.strip(),

            "date_application_sent": application_sent_value,
            "application_date": (
                application_sent_value or date.today().isoformat()
            ),

            "date_bank_statement_started": bank_started_value,
            "date_bank_statement_matured": bank_matured_value,
            "date_tb_medical_test_booked": medical_booked_value,

            "total_tuition_fee": tuition_fee.strip(),
            "scholarship": scholarship.strip(),
            "tuition_fee_paid": tuition_paid.strip(),

            "date_cas_coe_final_offer_received": offer_received_value,
            "date_visa_application_launched": visa_launched_value,

            "current_status_date": current_status_date_value,
            "current_status_comments": current_status_comments.strip(),

            "processing_fee_status": (
                "" if processing_fee == "Select"
                else processing_fee
            ),

            "application_source": (
                "" if source == "Select" else source
            ),

            "counselor": counselor.strip(),
            "office": office.strip(),
            "agent_non_panel_applications": agent.strip(),

            "application_status": application_status
        }

        try:
            client.table("students").insert(new_record).execute()

            # Save the application number for the success message
            st.session_state["last_application_number"] = application_number

            st.rerun()

        except Exception as error:
            st.error(
                "Application could not be saved. "
                "Please try again. Details: " + str(error)
            )


# --------------------------------------------------
# 4. PORTAL SELECTION
# --------------------------------------------------

portal = st.radio(
    "Choose Your Portal",
    ["Applicant Portal", "Admin Portal"],
    horizontal=True
)


# Show application number after successful submission
if "last_application_number" in st.session_state:

    saved_number = st.session_state.pop(
        "last_application_number"
    )

    st.success("Application Submitted Successfully!")

    st.write("Your Application Number:")

    st.code(saved_number)

    st.info(
        "Please save this application number for future reference."
    )


# --------------------------------------------------
# 5. APPLICANT PORTAL
# --------------------------------------------------

if portal == "Applicant Portal":

    st.title("Student Application Portal")

    st.write(
        "Welcome to EdX Consultants. "
        "Please complete the application form below."
    )

    st.info(
        "Your application will be submitted securely. "
        "You cannot view other applicants' information."
    )

    render_application_form(
        public_supabase,
        admin_mode=False
    )

    st.stop()


# --------------------------------------------------
# 6. ADMIN LOGIN
# --------------------------------------------------

st.title("Admin Portal")

if "supabase_access_token" not in st.session_state:

    st.subheader("Admin Login")

    with st.form("admin_login_form"):

        login_email = st.text_input("Admin Email")

        login_password = st.text_input(
            "Password",
            type="password"
        )

        login_button = st.form_submit_button("Login")

    if login_button:

        try:
            response = supabase.auth.sign_in_with_password({
                "email": login_email,
                "password": login_password
            })

            st.session_state["supabase_access_token"] = (
                response.session.access_token
            )

            st.session_state["supabase_refresh_token"] = (
                response.session.refresh_token
            )

            st.rerun()

        except Exception as error:
            st.error("Login failed. Please check your credentials.")

    st.stop()


# Restore authenticated admin session
try:

    supabase.auth.set_session(
        st.session_state["supabase_access_token"],
        st.session_state["supabase_refresh_token"]
    )

except Exception:

    st.session_state.pop("supabase_access_token", None)
    st.session_state.pop("supabase_refresh_token", None)

    st.error("Your session has expired. Please log in again.")

    st.stop()


# --------------------------------------------------
# 7. ADMIN DASHBOARD
# --------------------------------------------------

st.success("Admin Login Successful!")

if st.button("Logout"):

    try:
        supabase.auth.sign_out()
    except Exception:
        pass

    st.session_state.pop("supabase_access_token", None)
    st.session_state.pop("supabase_refresh_token", None)

    st.rerun()


st.divider()

st.header("Student Applications Dashboard")

# Retrieve all saved records
try:

    response = (
        supabase.table("students")
        .select("*")
        .order("created_at", desc=True)
        .execute()
    )

    saved_records = response.data

except Exception as error:

    st.error("Could not retrieve student records: " + str(error))
    st.stop()


# Convert records into DataFrame
if saved_records:

    df = pd.DataFrame(saved_records)

    # DASHBOARD METRICS
    st.subheader("Application Overview")

    total_applications = len(df)

    pending = (
        (df["application_status"] == "Pending").sum()
        if "application_status" in df.columns else 0
    )

    in_progress = (
        (df["application_status"] == "In Progress").sum()
        if "application_status" in df.columns else 0
    )

    completed = (
        (df["application_status"] == "Completed").sum()
        if "application_status" in df.columns else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Applications", total_applications)
    c2.metric("Pending", int(pending))
    c3.metric("In Progress", int(in_progress))
    c4.metric("Completed", int(completed))

    st.divider()

    # APPLICATION STATUS CHART
    st.subheader("Applications by Status")

    if "application_status" in df.columns:

        status_counts = (
            df["application_status"]
            .fillna("Not Specified")
            .value_counts()
        )

        st.bar_chart(status_counts)

    # COUNTRY CHART
    st.subheader("Applications by Country")

    if "country" in df.columns:

        country_counts = (
            df["country"]
            .replace("", "Not Specified")
            .fillna("Not Specified")
            .value_counts()
        )

        st.bar_chart(country_counts)

    # UNIVERSITY CHART
    st.subheader("Applications by University")

    if "university" in df.columns:

        university_counts = (
            df["university"]
            .replace("", "Not Specified")
            .fillna("Not Specified")
            .value_counts()
        )

        st.bar_chart(university_counts)

    st.divider()

    # ALL APPLICATION RECORDS
    st.subheader("All Saved Student Applications")

    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )

    # DOWNLOAD REPORT
    st.subheader("Download Application Report")

    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download All Applications (CSV)",
        data=csv_data,
        file_name="EdX_Student_Applications.csv",
        mime="text/csv"
    )

else:

    st.info("No student applications have been submitted yet.")


# --------------------------------------------------
# 8. ADMIN APPLICATION FORM
# --------------------------------------------------

st.divider()

st.header("Add a New Student Application")

st.write(
    "Admin can also submit an application using the same form "
    "available in the Applicant Portal."
)

render_application_form(
    supabase,
    admin_mode=True
)
