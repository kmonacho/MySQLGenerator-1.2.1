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

        print("\n========== OUVERTURE CONNEXION MYSQL ==========",
            flush=True)

        try:
            password = os.environ.get("DB_PASSWORD")

            params = {
                "host": "127.0.0.1",
                "port": 3306,
                "user": self.config.get("mysql", "user"),
                "password": password,
                "connection_timeout": 5,
                "use_pure": True
            }

            if database:
                params["database"] = database

            print("Paramètres récupérés.", flush=True)
            print("Connexion en cours...", flush=True)

            connection = mysql.connector.connect(**params)

            print("Connexion MySQL établie.", flush=True)

            if connection.is_connected():
                print("Connexion active.", flush=True)
                return connection

            connection.close()
            print("Connexion inactive.", flush=True)
            return None

        except Exception as e:

            print("ERREUR MYSQL :", type(e).__name__, flush=True)
            print("DETAIL :", str(e), flush=True)
            traceback.print_exc()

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

    def lire_metadata_table(self, database_name):
        table_display_name = None
        table_description = None

        conn = None
        try:
            conn = self.ouvrir_connection(database=database_name)
            if conn is None:
                return []
            curseur = conn.cursor()
            curseur.execute("SELECT display_table_name, description FROM app_tables")
            var = curseur.fetchone()
            table_display_name = var[0]
            table_description = var[1]
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            if conn:
                self.fermer_connection(conn)
        return table_display_name, table_description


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

    def describe_table_columns_name(self,database_name, table_name):
        conn = None
        try:
            conn = self.ouvrir_connection(database=database_name)
            if conn is None:
                return []
            curseur = conn.cursor()
            curseur.execute(f"DESCRIBE {table_name}")
            columns_name = [desc[0] for desc in curseur.description]
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            if conn:
                self.fermer_connection(conn)
        return columns_name

    def describe_data(self,database_name, table_name):
            conn = None
            try:
                conn = self.ouvrir_connection(database=database_name)
                if conn is None:
                    return []
                curseur = conn.cursor()
                curseur.execute(f"DESCRIBE {table_name}")
                data = curseur.fetchall()
                curseur.close()
            except Error:
                print(traceback.format_exc())
            finally:
                if conn:
                    self.fermer_connection(conn)
            return data
        
    def get_columns_types(self, database_name, table_name):
        conn = self.ouvrir_connection()
        
        if conn is None:
            print("ECHEC : aucune connexion MySQL")
            return False

        print("Connexion obtenue, début de création...")

        try:
            curseur = conn.cursor()

           
            curseur.execute(
               "SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE"
                " FROM information_schema.COLUMNS"
                " WHERE TABLE_SCHEMA = %s AND TABLE_NAME = %s",
                (database_name, table_name,)
                
            )
            lignes = curseur.fetchall()
            column_name, data_type, column_type = zip(*lignes)
            curseur.close()


        except Exception as e:
            print("ERREUR LORS DE LA CREATION :")
            print(type(e).__name__, str(e))
            print(traceback.format_exc())
            return False

        finally:
            self.fermer_connection(conn)
        
        return column_name, data_type, column_type

       