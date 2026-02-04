import streamlit as st
import pandas as pd
from db import get_connection

st.set_page_config(page_title="Complaint Management System", layout="centered")

st.title("📢 Online Complaint Management System")

# sidebar
role = st.sidebar.selectbox(
    "Select Role",
    ["User", "Admin"]
)


# ================= user section ===================

if role == "User":
    st.subheader("Submit a Complaint")

    name = st.text_input("Name")
    email = st.text_input("Email")
    category = st.selectbox(
        "Complaint Category",
        ["Electricity", "Water", "Internet", "Road", "Other"]
    )
    description = st.text_area("Describe your issue")

    if st.button("Submit Complaint"):
        if not name or not email or not description:
            st.error("All fields are required")
        else:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO complaints (name, email, category, description)
                VALUES (%s, %s, %s, %s)
                """,
                (name, email, category, description)
            )
            conn.commit()
            complaint_id = cursor.lastrowid
            conn.close()

            st.success("Complaint submitted successfully")
            st.info(f"Your Complaint ID is: {complaint_id}")


# ================= admin section ==================

elif role == "Admin":
    st.subheader("Admin Panel")

    admin_menu = st.sidebar.selectbox(
        "Admin Menu",
        ["View All Complaints", "Search Complaint", "Update Status"]
    )

    # view all
    if admin_menu == "View All Complaints":
        conn = get_connection()
        df = pd.read_sql("SELECT * FROM complaints", conn)
        conn.close()

        if df.empty:
            st.warning("No complaints found")
        else:
            for _, row in df.iterrows():
                with st.expander(f"Complaint ID: {row['id']} | Status: {row['status']}"):
                    st.write("Name:", row["name"])
                    st.write("Email:", row["email"])
                    st.write("Category:", row["category"])
                    st.write("Description:", row["description"])
                    st.write("Created At:", row["created_at"])

    # search all
    elif admin_menu == "Search Complaint":
        cid = st.number_input("Enter Complaint ID", min_value=1, step=1)

        if st.button("Search"):
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM complaints WHERE id=%s", (cid,))
            result = cursor.fetchone()
            conn.close()

            if result:
                st.success("Complaint Found")
                st.write(result)
            else:
                st.error("Complaint not found")

    # update status
    elif admin_menu == "Update Status":
        cid = st.number_input("Complaint ID", min_value=1, step=1)
        status = st.selectbox(
            "Status",
            ["Open", "In Progress", "Closed"]
        )

        if st.button("Update Status"):
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE complaints SET status=%s WHERE id=%s",
                (status, cid)
            )
            conn.commit()
            conn.close()
            st.success("Complaint status updated successfully")
