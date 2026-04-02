import sqlite3
import datetime

conn = sqlite3.connect("bot.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    user_id INTEGER PRIMARY KEY,
    balance REAL DEFAULT 0,
    referrals INTEGER DEFAULT 0,
    invited_by INTEGER,
    banned INTEGER DEFAULT 0,
    last_gift TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS withdraws(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    amount REAL,
    status TEXT DEFAULT 'pending'
)
""")

conn.commit()

def add_user(uid, invited=None):
    cursor.execute("INSERT OR IGNORE INTO users(user_id, invited_by) VALUES(?,?)", (uid, invited))
    conn.commit()

def get_balance(uid):
    cursor.execute("SELECT balance FROM users WHERE user_id=?", (uid,))
    row = cursor.fetchone()
    return row[0] if row else 0

def update_balance(uid, amount):
    cursor.execute("UPDATE users SET balance=balance+? WHERE user_id=?", (amount, uid))
    conn.commit()

def daily_gift(uid):
    today = str(datetime.date.today())
    cursor.execute("SELECT last_gift FROM users WHERE user_id=?", (uid,))
    row = cursor.fetchone()
    if row and row[0] == today:
        return False
    cursor.execute("UPDATE users SET last_gift=? WHERE user_id=?", (today, uid))
    conn.commit()
    return True

def get_users():
    cursor.execute("SELECT user_id FROM users")
    return cursor.fetchall()

def add_withdraw(uid, amount):
    cursor.execute("INSERT INTO withdraws(user_id, amount) VALUES(?,?)", (uid, amount))
    conn.commit()
    return cursor.lastrowid
