
from database import connect_db
from cryptography.fernet import Fernet, InvalidToken


def save_account(user_id, app_name, email, password):
    encrypted_password = encrypt_password(password, load_key())

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO saved_accounts
        (user_id, app_name, email, encrypted_password)
        VALUES (?, ?, ?, ?)
    """,
        (user_id, app_name, email, encrypted_password),
    )

    conn.commit()
    conn.close()

    return True



def encrypt_password(password: str, key: bytes) -> str:
    f = Fernet(key)
    return f.encrypt(password.encode("utf-8")).decode("utf-8")


def decrypt_password(encrypted_password: str, key: bytes) -> str:
    f = Fernet(key)
    try:
        return f.decrypt(encrypted_password.encode("utf-8")).decode("utf-8")
    except InvalidToken:
        raise ValueError()
    
def load_key():
     with open("secret.key", "rb") as key_file:
        return key_file.read() 