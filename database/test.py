import mysql.connector
import os
import traceback
import time

print("DEBUT DU TEST MYSQL", flush=True)

password = os.environ.get("DB_PASSWORD")

print("Mot de passe défini :", password is not None, flush=True)

try:
    print("Tentative de connexion...", flush=True)

    debut = time.time()

    conn = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password=password,
        connection_timeout=5,
        use_pure=True
    )

    print("Connexion réussie !", flush=True)
    print("Durée :", time.time() - debut, flush=True)

    cursor = conn.cursor()
    cursor.execute("SHOW DATABASES")

    for database in cursor.fetchall():
        print(database, flush=True)

    cursor.close()
    conn.close()

except BaseException as e:
    print("ERREUR :", repr(e), flush=True)
    traceback.print_exc()

print("FIN DU TEST MYSQL", flush=True)