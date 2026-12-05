import mysql.connector

conn = mysql.connector.connect(
    host="127.0.0.1",
    port=3306,
    database="resqflow",
    user="resq",
    password="resq123",
)
cur = conn.cursor()
cur.execute("SELECT 'connexion OK', DATABASE(), USER()")
print(cur.fetchone())

cur.execute("SHOW TABLES")
tables = [row[0] for row in cur.fetchall()]
print("Tables :", tables if tables else "(aucune, la base est vide)")

cur.close()
conn.close()
