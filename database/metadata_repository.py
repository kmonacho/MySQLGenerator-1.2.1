import re
import traceback
import os
import configparser
import mysql.connector
from mysql.connector import Error

print("FICHIER METADATA REPOSITORY :", __file__, flush=True)

class MetadataRepository:

    def __init__(self, db_name, table_name, config_file="config.ini"):
        self.db_name = db_name
        self.table_name = table_name
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
        print(os.getcwd())
        print(self.config.sections())  # affiche les sections réellement lues
    

    def ouvrir_connection(self, database=None):

        try:
            password = os.environ.get("DB_PASSWORD")

            print(">>> Tentative de connexion MySQL")
            print(">>> Hôte :", self.config.get("mysql", "host"))
            print(">>> Utilisateur :", self.config.get("mysql", "user"))
            print(">>> Mot de passe défini :", password is not None)

            params = {
                "host": self.config.get("mysql", "host"),
                "port": self.config.getint("mysql", "port"),
                "user": self.config.get("mysql", "user"),
                "password": password
            }

            if database:
                params["database"] = database

            connection = mysql.connector.connect(**params)

            if connection.is_connected():
                print(">>> Connexion MySQL réussie")
                return connection

        except Exception as e:
            print(">>> ERREUR CONNEXION :", type(e).__name__, str(e))
            traceback.print_exc()
            return None

    def fermer_connection(self, connection):
        if connection and connection.is_connected():
            connection.close()
            print("Connexion MySQL fermée.")
    """
    def create_metadata_tables(self, columns, display_name, description):
        conn = self.ouvrir_connection()          # sans base pour DROP/CREATE
        if conn is None:
            return ""
        sql = ""
        try:
            curseur = conn.cursor()
            curseur.execute(f"DROP DATABASE IF EXISTS `{self.db_name}`")
            curseur.execute(f"CREATE DATABASE `{self.db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            curseur.execute(f"USE `{self.db_name}`")
            sql = f"CREATE TABLE `{self.table_name}` (\n"
            sql += self.make_columns_definition(columns)
            sql += "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
            print(sql)
            curseur.execute(sql)
            # creation de la table de description app_tables
            sql = "CREATE TABLE `app_tables` (\n"
            sql += "id INT AUTO_INCREMENT PRIMARY KEY, \ndisplay_table_name VARCHAR (150),\ndescription TEXT \n"
            sql += "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
            print(sql)
            curseur.execute(sql)
            # création de la table app_columns qui stocke les définitions des colonnes de la tables créee
            sql = "CREATE TABLE `app_columns` (\nid INT AUTO_INCREMENT PRIMARY KEY, \n"
            sql += self.make_columns_definition_from_description(columns)
            sql += "\n) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
            print(sql)
            curseur.execute(sql)
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            self.fermer_connection(conn)
        return sql
    """
    def create_metadata_tables(self, columns, display_name, description):

        print("\n========== DEBUT CREATE_METADATA_TABLES ==========")

        print("Base de données :", self.db_name)
        print("Nom de table :", self.table_name)
        print("Nombre de colonnes :", len(columns))

        conn = self.ouvrir_connection()

        if conn is None:
            print("ECHEC : aucune connexion MySQL")
            return False

        print("Connexion obtenue, début de création...")

        try:
            curseur = conn.cursor()

            print("1. Suppression de la base...")
            curseur.execute(
                f"DROP DATABASE IF EXISTS `{self.db_name}`"
            )

            print("2. Création de la base...")
            curseur.execute(
                f"CREATE DATABASE `{self.db_name}` "
                "CHARACTER SET utf8mb4 "
                "COLLATE utf8mb4_unicode_ci"
            )

            print("3. Sélection de la base...")
            curseur.execute(f"USE `{self.db_name}`")

            print("4. Création de la table principale...")
            sql = f"""
            CREATE TABLE `{self.table_name}` (
                {self.make_columns_definition(columns)}
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            print(sql)
            curseur.execute(sql)

            print("5. Création de app_tables...")
            sql = """
            CREATE TABLE `app_tables` (
                id INT AUTO_INCREMENT PRIMARY KEY,
                display_table_name VARCHAR(150),
                description TEXT,
                date_table DATE NOT NULL UNIQUE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            curseur.execute(sql)

            print("6. Création de app_columns...")
            sql = """
                CREATE TABLE `app_columns` (
                    id INT AUTO_INCREMENT PRIMARY KEY, 
                    name VARCHAR(150) NOT NULL,
                    sql_type VARCHAR(150) NOT NULL,
                    length INT,
                    source_type VARCHAR(180),
                    `values` TEXT,
                    source_table VARCHAR(150),
                    display_field VARCHAR(150),
                    value_field VARCHAR(150),
                    depends_on VARCHAR(180),
                    is_unique BOOLEAN NOT NULL DEFAULT FALSE,
                    is_not_null BOOLEAN NOT NULL DEFAULT FALSE,
                    default_values VARCHAR(150),
                    visible BOOLEAN NOT NULL DEFAULT TRUE,
                    editable BOOLEAN NOT NULL DEFAULT TRUE    
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            print(sql)
            curseur.execute(sql)

            print("Les trois tables ont été créées avec succès.")

            curseur.close()
            return True

        except Exception as e:
            print("ERREUR LORS DE LA CREATION :")
            print(type(e).__name__, str(e))
            print(traceback.format_exc())
            return False

        finally:
            self.fermer_connection(conn)


    def make_columns_definition(self, columns):
        sql = "id INT AUTO_INCREMENT PRIMARY KEY"
        for index, column in enumerate(columns):
            sql += ",\n"
            sql += f"`{column['name']}` {column['sql_type']}"
            if column["sql_type"] == "VARCHAR":
                sql += f"({column['length']})"
            elif column["sql_type"] == "ENUM":
                values = column["options"]["values"]
                enum_values = ", ".join(f"'{v}'" for v in values)
                sql += f"({enum_values})"

            # not_null : booléen -> mot-clé SQL
            if column["constraints"]["not_null"]:
                sql += " NOT NULL"

            # unique : booléen -> mot-clé SQL
            if column["constraints"]["unique"]:
                sql += " UNIQUE"
            if column["default_value"]:
                sql += f" DEFAULT {column['default_value']}"

        return sql

   
    def insert_values_in_metadata_tables(self, columns, display_name, description):
        sql = """
            INSERT INTO app_columns (name, sql_type, length, source_type, values,
                source_table, display_field, value_field, depends_on, is_unique, is_not_null, default_values,
                visible, editable) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """         
        conn = self.ouvrir_connection()
       
        if conn is None:
            print("ECHEC : aucune connexion MySQL")
            return False

        print("Connexion obtenue, début de création...")

        try:
            curseur = conn.cursor()

            print("1. Insert into app_columns...")
            print(
                columns['name'],
                columns['sql_type'],
                columns['length'],
                columns['display_type'],
                columns['options']['source_type'],
                columns['options']['values'],
                columns['options']['source_table'],
                columns['options']['display_field'],
                columns['options']['value_field'],
                columns['options']['demands_on'],
                columns['constraints']['unique'],
                columns['constraints']['not_null'],
                columns['default_value'],
                columns['visible'],
                columns['editable']
            )
            for column in columns:
                curseur.execute(
                    sql,
                    (
                        column['name'],
                        column['sql_type'],
                        column['length'],
                        column['display_type'],
                        column['options']['source_type'],
                        column['options']['values'],
                        column['options']['source_table'],
                        column['options']['display_field'],
                        column['options']['value_field'],
                        column['options']['demands_on'],
                        column['constraints']['unique'],
                        column['constraints']['not_null'],
                        column['default_value'],
                        column['visible'],
                        column['editable'],
                    ),
                    commit=True
                )
            curseur.close()
            return True
        
        except Exception as e:
            print("ERREUR LORS DE LA CREATION :")
            print(type(e).__name__, str(e))
            print(traceback.format_exc())
            return False

        finally:
            self.fermer_connection(conn)
        
 