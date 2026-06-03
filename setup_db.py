import mysql.connector
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD

conn = mysql.connector.connect(
    host=DB_HOST,
    port=DB_PORT,
    user=DB_USER,
    password=DB_PASSWORD
)

cursor = conn.cursor()

# Lire le fichier SQL
with open("init_db.sql", "r", encoding="utf-8") as f:
    sql_content = f.read()

# Diviser par ; et exécuter chaque commande
for statement in sql_content.split(";"):
    statement = statement.strip()
    if statement:
        try:
            cursor.execute(statement)
        except mysql.connector.Error as e:
            print(f"Erreur SQL: {e}")

conn.commit()
cursor.close()
conn.close()

print("Base de donnees initialisee!")
