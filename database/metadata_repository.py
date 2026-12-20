import re
import traceback
import os
import configparser
import mysql.connector
from mysql.connector import Error
from datetime import datetime

print("FICHIER METADATA REPOSITORY :", __file__, flush=True)

class MetadataRepository:

    def __init__(self, db_name, config_file="config.ini"):
        self.db_name = db_name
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
   
    def create_metadata_tables(self, columns, liste_tables_name, display_name, description):

        print("\n========== DEBUT CREATE_METADATA_TABLES ==========")

        print("Base de données :", self.db_name)
        print("Nom de table :", liste_tables_name)
        print("Nombre de colonnes :", len(columns))

        conn = self.ouvrir_connection()

        if conn is None:
            print("ECHEC : aucune connexion MySQL")
            return False

        print("Connexion obtenue, début de création...")

        try:
            curseur = conn.cursor()

            if len(liste_tables_name)==1 :
                print("0, effacement de la base si elle existe")
                curseur.execute(
                    f"DROP DATABASE IF EXISTS {self.db_name}"
                )
                
                print("1. Création de la base...")
                curseur.execute(
                    f"CREATE DATABASE `{self.db_name}` "
                    "CHARACTER SET utf8mb4 "
                    "COLLATE utf8mb4_unicode_ci"
                )

            print("2. Sélection de la base...")
            curseur.execute(f"USE `{self.db_name}`")

            print("3. Création de la table principale...")
            sql = f"""
            CREATE TABLE `{liste_tables_name[len(liste_tables_name)-1]}` (
                {self.make_columns_definition(columns)}
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
            print(sql)
            curseur.execute(sql)

            if len(liste_tables_name) == 1:
                print("4. Création de app_tables...")
                sql = """
                CREATE TABLE `app_tables` (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    table_name VARCHAR (200) NOT NULL UNIQUE,
                    display_table_name VARCHAR(150),
                    description TEXT,
                    date_table DATETIME NOT NULL UNIQUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
                """
                print(sql)
                curseur.execute(sql)

                print("5. Création de app_columns...")
                sql = """
                    CREATE TABLE `app_columns` (
                        id INT AUTO_INCREMENT PRIMARY KEY, 
                        table_name VARCHAR(250) NOT NULL,
                        name VARCHAR(150) NOT NULL,
                        sql_type VARCHAR(150) NOT NULL,
                        length INT,
                        display_type VARCHAR (190) NOT NULL,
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
            else:
                print(f"La table {liste_tables_name[len(liste_tables_name)-1]} a été créée avec succès.")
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

            column_name = column["name"]
            sql_type = column["sql_type"].upper()

            sql += f"`{column_name}` {sql_type}"

            if sql_type == "VARCHAR":
                sql += f"({column['length']})"

            elif sql_type == "ENUM":

                values = column["options"].get("values", [])

                if isinstance(values, str):
                    import json
                    try:
                        values = json.loads(values)
                    except json.JSONDecodeError:
                        values = [
                            value.strip()
                            for value in values.split(";")
                            if value.strip()
                        ]

                if not values:
                    raise ValueError(
                        f"Le champ ENUM '{column_name}' ne contient aucune valeur."
                    )

                # Échappement des valeurs destinées à la définition SQL ENUM
                enum_values = []

                for value in values:
                    value = str(value)
                    value = value.replace("\\", "\\\\")
                    value = value.replace("'", "''")
                    enum_values.append(f"'{value}'")

                sql += "(" + ", ".join(enum_values) + ")"

            # NOT NULL
            if column["constraints"]["not_null"]:
                sql += " NOT NULL"

            # UNIQUE
            if column["constraints"]["unique"]:
                sql += " UNIQUE"

            # DEFAULT
            if column["default_value"] is not None:
                default_value = column["default_value"]

                if sql_type in (
                    "VARCHAR",
                    "TEXT",
                    "MEDIUMTEXT",
                    "LONGTEXT",
                    "ENUM"
                ):
                    default_value = str(default_value)
                    default_value = default_value.replace("\\", "\\\\")
                    default_value = default_value.replace("'", "''")

                    sql += f" DEFAULT '{default_value}'"

                else:
                    sql += f" DEFAULT {default_value}"

        return sql

   
    
    def insert_values_in_metadata_tables(
        self,
        columns,
        liste_table_name,
        index,
        database_name,
        display_name,
        description
    ):

        sql = """
            INSERT INTO app_columns (
                name, table_name, sql_type, length, display_type, source_type, `values`,
                source_table, display_field, value_field, depends_on,
                is_unique, is_not_null, default_values,
                visible, editable
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        conn = self.ouvrir_connection(database_name)

        if conn is None:
            print("ECHEC : aucune connexion MySQL")
            return False

        print("Connexion obtenue, début de création...")

        try:
            curseur = conn.cursor()

            print("1. Insert into app_columns...")

            for column in columns:

                valeurs = column["options"].get("values", [])

                # Enregistrement des valeurs ENUM sous forme JSON
                if isinstance(valeurs, (list, dict)):
                    import json
                    valeurs = json.dumps(valeurs, ensure_ascii=False)

                depends_on = column["options"]["depends_on"]

                if isinstance(depends_on, (list, dict)):
                    import json
                    depends_on = json.dumps(depends_on, ensure_ascii=False)

                default_value = column["default_value"]

                if isinstance(default_value, (list, dict)):
                    import json
                    default_value = json.dumps(default_value, ensure_ascii=False)

                print(
                    f"liste_table_name {liste_table_name} / index : {index}"
                )

                curseur.execute(
                    sql,
                    (
                        column["name"],
                        liste_table_name[index],
                        column["sql_type"],
                        column["length"],
                        column["display_type"],
                        column["options"]["source_type"],
                        valeurs,
                        column["options"]["source_table"],
                        column["options"]["display_field"],
                        column["options"]["value_field"],
                        depends_on,
                        column["constraints"]["unique"],
                        column["constraints"]["not_null"],
                        default_value,
                        column["visible"],
                        column["editable"]
                    )
                )

            sql = """
                INSERT INTO app_tables (
                    table_name, display_table_name, description, date_table
                )
                VALUES (%s, %s, %s, %s)
            """

            table = liste_table_name[index]

            now = datetime.now()
            date_sql = now.strftime("%Y-%m-%d %H:%M:%S")

            curseur.execute(
                sql,
                (
                    table,
                    display_name,
                    description,
                    date_sql
                )
            )

            conn.commit()
            curseur.close()

            print("Création des métadonnées terminée.")
            return True

        except Exception as e:

            conn.rollback()

            print("ERREUR LORS DE LA CREATION :")
            print(type(e).__name__, str(e))
            print(traceback.format_exc())

            return False

        finally:
            self.fermer_connection(conn)

 