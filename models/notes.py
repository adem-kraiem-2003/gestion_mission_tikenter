import mysql.connector
from db import get_connection


def _init_table():
    conn = get_connection()
    if conn is None:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id INT AUTO_INCREMENT PRIMARY KEY,
                expediteur VARCHAR(100) NOT NULL,
                message TEXT NOT NULL,
                date_envoi DATETIME DEFAULT CURRENT_TIMESTAMP,
                lu TINYINT(1) DEFAULT 0
            )
        """)
        conn.commit()
        cursor.close()
    except mysql.connector.Error as e:
        print("Erreur creation table notes:", e)
    finally:
        if conn.is_connected():
            conn.close()


_init_table()


def envoyer_note(expediteur, message):
    if not message or not message.strip():
        return False, "Le message est vide."
    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO notes (expediteur, message) VALUES (%s, %s)",
            (expediteur, message.strip())
        )
        conn.commit()
        cursor.close()
        return True, "Note envoyee a la secretaire."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def get_notes():
    conn = get_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM notes ORDER BY date_envoi DESC")
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except mysql.connector.Error:
        return []
    finally:
        if conn.is_connected():
            conn.close()


def marquer_lu(note_id):
    conn = get_connection()
    if conn is None:
        return
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE notes SET lu=1 WHERE id=%s", (note_id,))
        conn.commit()
        cursor.close()
    except mysql.connector.Error:
        pass
    finally:
        if conn.is_connected():
            conn.close()


def supprimer_note(note_id):
    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM notes WHERE id=%s", (note_id,))
        conn.commit()
        cursor.close()
        return True, "Note supprimee."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()
