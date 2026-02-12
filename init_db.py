import sqlite3
import pandas as pd
import os

DB_NAME = "retail_cloud.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Branches table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS branches (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL
    )
    ''')

    # Daily Sales table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS daily_sales (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_id INTEGER,
        date DATE,
        day_of_week TEXT,
        total_sale REAL,
        cash_drops REAL,
        credit_card REAL,
        lotto_payout REAL,
        coupons REAL,
        till_total REAL,
        variances REAL,
        FOREIGN KEY (branch_id) REFERENCES branches(id)
    )
    ''')

    # Weekly Summaries (from the WEEK SALE sheet)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS weekly_summaries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_id INTEGER,
        week_number INTEGER,
        year INTEGER,
        start_date DATE,
        end_date DATE,
        total_sale REAL,
        lotto REAL,
        scratch_cards REAL,
        pay_point REAL,
        pay_zone REAL,
        shop_sale REAL,
        total_payouts REAL,
        total_wages REAL,
        banking REAL,
        FOREIGN KEY (branch_id) REFERENCES branches(id)
    )
    ''')

    # Payouts / Expenses
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS payouts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        branch_id INTEGER,
        date DATE,
        category TEXT, -- e.g., 'WAGES', 'FRESHWAYS', etc.
        details TEXT,
        amount REAL,
        FOREIGN KEY (branch_id) REFERENCES branches(id)
    )
    ''')

    # Users table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL, -- 'manager', 'boss', 'accountant', 'auditor'
        branch_id INTEGER,
        FOREIGN KEY (branch_id) REFERENCES branches(id)
    )
    ''')

    # Seed initial branches and users
    cursor.execute("INSERT OR IGNORE INTO branches (name) VALUES ('Branch 01')")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role, branch_id) VALUES ('boss', 'admin123', 'boss', NULL)")
    cursor.execute("INSERT OR IGNORE INTO users (username, password, role, branch_id) VALUES ('manager1', 'pass123', 'manager', 1)")

    conn.commit()
    conn.close()
    print("Database initialized successfully.")

if __name__ == "__main__":
    init_db()
