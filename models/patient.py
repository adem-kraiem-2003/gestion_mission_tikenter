import mysql.connector
from db import get_connection


def chercher_patients(keyword):
    conn = get_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, name, age, phone FROM patients WHERE name LIKE %s ORDER BY name",
            ("%" + keyword + "%",)
        )
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except mysql.connector.Error:
        return []
    finally:
        if conn.is_connected():
            conn.close()


def valider_patient(name, age, phone):
    if not name or len(name.strip()) < 2:
        return False, "Le nom est obligatoire (min 2 caracteres)."
    if not str(age).isdigit() or not (1 <= int(age) <= 120):
        return False, "L'age doit etre un nombre entre 1 et 120."
    if not phone or not phone.strip():
        return False, "Le telephone est obligatoire."
    return True, "OK"


def ajouter_patient(name, age, phone):
    ok, msg = valider_patient(name, age, phone)
    if not ok:
        return False, msg

    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO patients (name, age, phone) VALUES (%s, %s, %s)",
            (name.strip(), int(age), phone.strip())
        )
        conn.commit()
        cursor.close()
        return True, "Patient ajoute."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def get_all_patients():
    conn = get_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name, age, phone FROM patients ORDER BY id DESC")
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except mysql.connector.Error:
        return []
    finally:
        if conn.is_connected():
            conn.close()


def modifier_patient(patient_id, name, age, phone):
    ok, msg = valider_patient(name, age, phone)
    if not ok:
        return False, msg

    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE patients SET name=%s, age=%s, phone=%s WHERE id=%s",
            (name.strip(), int(age), phone.strip(), patient_id)
        )
        conn.commit()
        modifie = cursor.rowcount
        cursor.close()
        if modifie == 0:
            return False, "Aucun patient trouve."
        return True, "Patient modifie."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def supprimer_patient(patient_id):
    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM patients WHERE id=%s", (patient_id,))
        conn.commit()
        supprime = cursor.rowcount
        cursor.close()
        if supprime == 0:
            return False, "Aucun patient trouve."
        return True, "Patient supprime."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def modifier_notes_patient(patient_id, notes):
    """Modifie les notes d'un patient."""
    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE patients SET notes=%s WHERE id=%s",
            (notes.strip(), patient_id)
        )
        conn.commit()
        modifie = cursor.rowcount
        cursor.close()
        if modifie == 0:
            return False, "Patient introuvable."
        return True, "Notes mises a jour."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def get_patient_notes(patient_id):
    """Récupère les notes d'un patient."""
    conn = get_connection()
    if conn is None:
        return ""
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT notes FROM patients WHERE id=%s", (patient_id,))
        row = cursor.fetchone()
        cursor.close()
        return row["notes"] if row and row["notes"] else ""
    except mysql.connector.Error:
        return ""
    finally:
        if conn.is_connected():
            conn.close()
