import mysql.connector
from db import get_connection


def get_all_rendezvous():
    conn = get_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT r.id, p.name AS patient_name, r.patient_id,
                   r.date_rdv, r.description
            FROM rendezvous r
            JOIN patients p ON r.patient_id = p.id
            ORDER BY r.date_rdv DESC
        """)
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except mysql.connector.Error:
        return []
    finally:
        if conn.is_connected():
            conn.close()


def get_patients_liste():
    conn = get_connection()
    if conn is None:
        return []
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT id, name FROM patients ORDER BY name")
        rows = cursor.fetchall()
        cursor.close()
        return rows
    except mysql.connector.Error:
        return []
    finally:
        if conn.is_connected():
            conn.close()


def ajouter_rendezvous(patient_id, date_rdv, description):
    if not patient_id:
        return False, "Selectionnez un patient."
    if not date_rdv or not date_rdv.strip():
        return False, "La date est obligatoire."

    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO rendezvous (patient_id, date_rdv, description) VALUES (%s, %s, %s)",
            (patient_id, date_rdv.strip(), description.strip())
        )
        conn.commit()
        cursor.close()
        return True, "Rendez-vous ajoute."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def modifier_rendezvous(rdv_id, patient_id, date_rdv, description):
    if not patient_id:
        return False, "Selectionnez un patient."
    if not date_rdv or not date_rdv.strip():
        return False, "La date est obligatoire."

    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE rendezvous SET patient_id=%s, date_rdv=%s, description=%s WHERE id=%s",
            (patient_id, date_rdv.strip(), description.strip(), rdv_id)
        )
        conn.commit()
        modifie = cursor.rowcount
        cursor.close()
        if modifie == 0:
            return False, "Rendez-vous introuvable."
        return True, "Rendez-vous modifie."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()


def supprimer_rendezvous(rdv_id):
    conn = get_connection()
    if conn is None:
        return False, "Connexion impossible."
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM rendezvous WHERE id=%s", (rdv_id,))
        conn.commit()
        supprime = cursor.rowcount
        cursor.close()
        if supprime == 0:
            return False, "Rendez-vous introuvable."
        return True, "Rendez-vous supprime."
    except mysql.connector.Error as e:
        return False, "Erreur: " + str(e)
    finally:
        if conn.is_connected():
            conn.close()
