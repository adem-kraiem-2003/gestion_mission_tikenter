import mysql.connector
import hashlib
import secrets
from db import get_connection



def verify_password(password, hashed):
    """Vérifie si le mot de passe correspond au hash."""
    try:
        salt, pwd_hash = hashed.split('$')
        return hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000).hex() == pwd_hash
    except:
        return False
def authenticate_user(email, password):
    if not email or not password:
        return False, "Email et mot de passe requis.", None

    email = email.strip().lower()

    conn = get_connection()
    if conn is None:
        return False, "Connexion base de donnees impossible.", None

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, email, role, password FROM users WHERE email = %s LIMIT 1",
            (email,)
        )
        user = cursor.fetchone()
        cursor.close()

        if user is None:
            return False, "Email ou mot de passe incorrect.", None

        if not verify_password(password, user["password"]):
            return False, "Email ou mot de passe incorrect.", None

        role = user["role"].strip().lower()
        if role not in ("medecin", "secretaire"):
            return False, "Role non reconnu.", None

        user["role"] = role
        return True, "Connexion reussie.", user

    except mysql.connector.Error as e:
        return False, "Erreur base de donnees: " + str(e), None
    finally:
        if conn.is_connected():
            conn.close()
