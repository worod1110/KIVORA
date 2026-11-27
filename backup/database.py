
import sqlite3

def connect_db():
    conn = sqlite3.connect("kivora.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_tables():
    conn = connect_db()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS saved_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            app_name TEXT NOT NULL,
            email TEXT,
            encrypted_password TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)


    cursor.execute("""
CREATE TABLE IF NOT EXISTS vault_files (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    original_name TEXT NOT NULL,
    stored_name TEXT NOT NULL,
    file_type TEXT,
    file_path TEXT NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
""")
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_tables()
    print("KIVORA Database created successfully!")


def register_user(username, password):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users (username, password)
        VALUES (?, ?)
    """, (username, password))

        conn.commit()
        conn.close()

def login_user(username, password):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT * FROM users
        WHERE username = ? AND password = ?
    """,
        (username, password),
    )

    user = cursor.fetchone()
    conn.close()

    return user
def add_account(user_id, app_name, email, encrypted_password):
        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO saved_accounts
        (user_id, app_name, email, encrypted_password)
        VALUES (?, ?, ?, ?)
    """, (user_id, app_name, email, encrypted_password))

        conn.commit()
        conn.close()

def get_accounts(user_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM saved_accounts WHERE user_id = ?", (user_id,)
    )
    accounts = cursor.fetchall()
    conn.close()
    return accounts

def update_account(account_id, user_id, app_name, email, encrypted_password):
     conn = connect_db()
     cursor = conn.cursor()

     cursor.execute("""
    UPDATE saved_accounts
    SET app_name = ?, email = ?, encrypted_password = ?
    WHERE id = ? AND user_id = ?
""", (app_name, email, encrypted_password, account_id, user_id))
     updated = cursor.rowcount > 0

     conn.commit()
     conn.close() 
     return updated 


def delete_account(account_id, user_id):
     conn = connect_db()
     cursor = conn.cursor()

     cursor.execute("""
    DELETE FROM saved_accounts
    WHERE id = ? AND user_id = ?
""", (account_id, user_id))
     deleted = cursor.rowcount > 0
 
     conn.commit()
     conn.close()
     return deleted 
def save_file_record(user_id, original_name, stored_name, file_type, file_path):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        INSERT INTO vault_files
        (user_id, original_name, stored_name, file_type, file_path)
        VALUES (?, ?, ?, ?, ?)
        """, (user_id, original_name, stored_name, file_type, file_path))

        file_id = cursor.lastrowid
        conn.commit()
        return file_id
    finally:
        conn.close()

def get_user_files(user_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        SELECT * FROM vault_files
        WHERE user_id = ?
        """, (user_id,))

        files = cursor.fetchall()
        return files
    finally:
        conn.close()

def delete_file_record(file_id, user_id):
    conn = connect_db()
    try:
        cursor = conn.cursor()
        cursor.execute("""
        DELETE FROM vault_files
        WHERE id = ? AND user_id = ?
        """, (file_id, user_id))

        deleted = cursor.rowcount > 0
        conn.commit()
        return deleted
    finally:
        conn.close() 