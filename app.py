import streamlit as st
import sqlite3
import pandas as pd
import datetime

DB_NAME = "retail_cloud.db"

def get_connection():
    return sqlite3.connect(DB_NAME)

def login():
    st.sidebar.title("Login")
    username = st.sidebar.text_input("Username")
    password = st.sidebar.text_input("Password", type="password")
    if st.sidebar.button("Login"):
        conn = get_connection()
        query = "SELECT role, branch_id FROM users WHERE username = ? AND password = ?"
        user = pd.read_sql(query, conn, params=(username, password))
        conn.close()
        if not user.empty:
            st.session_state['logged_in'] = True
            st.session_state['username'] = username
            st.session_state['role'] = user.iloc[0]['role']
            st.session_state['branch_id'] = user.iloc[0]['branch_id']
            st.rerun()
        else:
            st.sidebar.error("Invalid username or password")

if 'logged_in' not in st.session_state:
    st.set_page_config(page_title="Retail Cloud Dashboard", layout="wide")
    st.title("Retail Business Cloud System")
    login()
    st.info("Please login from the sidebar (Try boss/admin123 or manager1/pass123)")
else:
    st.set_page_config(page_title="Retail Cloud Dashboard", layout="wide")
    role = st.session_state['role']
    branch_id = st.session_state['branch_id']
    
    st.sidebar.title(f"Welcome, {st.session_state['username']}")
    if st.sidebar.button("Logout"):
        del st.session_state['logged_in']
        st.rerun()

    menu = ["Dashboard", "Manual Data Entry", "Reports"]
    choice = st.sidebar.selectbox("Menu", menu)

    conn = get_connection()

    if choice == "Dashboard":
        st.title("📊 Sales Dashboard")
        
        # Filter for Boss/Accountant
        if role in ['boss', 'accountant', 'auditor']:
            branches = pd.read_sql("SELECT * FROM branches", conn)
            branch_names = ["All"] + branches['name'].tolist()
            selected_branch = st.selectbox("Select Branch", branch_names)
            
            if selected_branch == "All":
                df_sales = pd.read_sql("SELECT * FROM daily_sales", conn)
            else:
                b_id = branches[branches['name'] == selected_branch]['id'].values[0]
                df_sales = pd.read_sql(f"SELECT * FROM daily_sales WHERE branch_id = {b_id}", conn)
        else:
            # Manager sees only their branch
            df_sales = pd.read_sql(f"SELECT * FROM daily_sales WHERE branch_id = {branch_id}", conn)
            st.subheader(f"Data for Branch ID: {branch_id}")

        if not df_sales.empty:
            df_sales['date'] = pd.to_datetime(df_sales['date'])
            st.line_chart(df_sales.set_index('date')['total_sale'])
            
            st.subheader("Recent Daily Sales")
            st.dataframe(df_sales.tail(10))
        else:
            st.write("No data available yet.")

    elif choice == "Manual Data Entry":
        st.title("📝 Manual Data Entry")
        if role == 'manager' or role == 'boss':
            with st.form("entry_form"):
                st.write("Enter Daily Sales Data")
                date = st.date_input("Date", datetime.date.today())
                day = st.selectbox("Day", ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"])
                total_sale = st.number_input("Total Sale", min_value=0.0)
                cash_drops = st.number_input("Cash Drops", min_value=0.0)
                cc = st.number_input("Credit Card", min_value=0.0)
                
                submitted = st.form_submit_button("Save Data")
                if submitted:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO daily_sales (branch_id, date, day_of_week, total_sale, cash_drops, credit_card)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (branch_id, str(date), day, total_sale, cash_drops, cc))
                    conn.commit()
                    st.success("Data saved successfully!")
        else:
            st.warning("Only Managers and Boss can enter data.")

    elif choice == "Reports":
        st.title("📈 Weekly Reports")
        df_weekly = pd.read_sql("SELECT * FROM weekly_summaries", conn)
        st.dataframe(df_weekly)

    conn.close()
