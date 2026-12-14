import configparser
import mysql.connector
import os
from mysql.connector import Error
import traceback


class DBConnection:
  

    def __init__(self, config_file="config.ini"):
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
        import os
        print(os.getcwd())
        print(self.config.sections())  # affiche les sections réellement lues
 

    def ouvrir_connection(self, database=None):
        """Ouvre une connexion MySQL."""
        try:
            params = {
                "host": self.config.get("mysql", "host"),
                "port": self.config.getint("mysql", "port"),
                "user": self.config.get("mysql", "user"),
                "password": os.environ.get("DB_PASSWORD")
            }
            # Priorité au paramètre, sinon fallback sur le config
            if database:
                params["database"] = database
            elif self.config.has_option("mysql", "database"):
                params["database"] = self.config.get("mysql", "database")

            connection = mysql.connector.connect(**params)

            if connection.is_connected():
                return connection

        except Error as e:
            print(f"Erreur de connexion MySQL : {e}")
            return None

    def fermer_connection(self, connection):
        if connection and connection.is_connected():
            connection.close()
            print("Connexion MySQL fermée.")



    def executer(self, sql, params=None, commit=False, database=None):
        conn = self.ouvrir_connection(database)
        if conn is None:
            return None
        curseur = conn.cursor(dictionary=True)
        curseur.execute(sql, params or ())
        if commit:
            conn.commit()
        return curseur

    def lister_nom_bd(self):
        # Pas de base nécessaire
        curseur = self.executer("SHOW DATABASES")
        return [row["Database"] for row in curseur.fetchall()]


    def un_resultat(self, sql, params=None):
        curseur = self.executer(sql, params)
        return curseur.fetchone()


    def tous_les_resultats(self, sql, params=None, database=None):
        curseur = self.executer(sql, params, database=database)
        return curseur.fetchall()

    def lister_nom_bd(self):
        conn = self.ouvrir_connection()  # sans base
        if conn is None:
            return []
        curseur = conn.cursor()
        curseur.execute("SHOW DATABASES")
        bases = [row[0] for row in curseur.fetchall()]
        curseur.close()
        conn.close()
        return bases

    def lister_nom_tables(self, nom_db):
        conn = self.ouvrir_connection(database=nom_db)
        if conn is None:
            return []
        curseur = conn.cursor()
        curseur.execute("SHOW TABLES")
        tables = [row[0] for row in curseur.fetchall()]
        curseur.close()
        conn.close()
        return tables

    def trouver_nom_colonnes(self, db_name, table_name):
        conn = None
        colonnes = []                      # ← initialisation
        try:
            conn = self.ouvrir_connection(database=db_name)
            if conn is None:
                return []
            curseur = conn.cursor()
            curseur.execute(f"SELECT * FROM `{table_name}`")
            colonnes = [desc[0] for desc in curseur.description]
            curseur.fetchall()             # ← vide les lignes non lues
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            if conn:                       # ← protection si ouvrir_connection a levé
                self.fermer_connection(conn)
        return colonnes


    def obtenir_donnees(self, db_name, table_name):
        data = []
        conn = None
        try:
            conn = self.ouvrir_connection(database=db_name)
            if conn is None:
                return []
            curseur = conn.cursor()
            curseur.execute(f"SELECT * FROM `{table_name}`")
            data = curseur.fetchall()
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            self.fermer_connection(conn)
        return data
