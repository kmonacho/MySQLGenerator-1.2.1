import re
import traceback
import os
import configparser
import mysql.connector
from mysql.connector import Error


class MetadataRepository:

    def __init__(self, db_name, table_name, config_file="config.ini"):
        self.db_name = db_name
        self.table_name = table_name
        self.config = configparser.ConfigParser()
        self.config.read(config_file)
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

    def create_metadata_tables(self, columns):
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
            curseur.execute(sql)
            curseur.close()
        except Error:
            print(traceback.format_exc())
        finally:
            self.fermer_connection(conn)
        return sql

    def make_columns_definition(self, columns):
        sql = "id INT AUTO_INCREMENT PRIMARY KEY"
        for index, column in enumerate(columns):
            sql += ",\n"
            sql += f"`{column['name']}` {column['sql_type']}"
            if column["sql_type"] == "VARCHAR":
                sql += f"({column['length']})"
            elif column["sql_type"] == "ENUM":
                sql += f"({column['options']['values']})"

            # not_null : booléen -> mot-clé SQL
            if column["constraints"]["not_null"]:
                sql += " NOT NULL"

            # unique : booléen -> mot-clé SQL
            if column["constraints"]["unique"]:
                sql += " UNIQUE"

        return sql
                    
       

        
             
       
