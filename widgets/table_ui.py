from tkinter import ttk
import tkinter as tk
import tkinter

from database.connection import DBConnection



class TableUI(tkinter.Toplevel):

    def __init__(self, root, db_connection, database_name, table_name, table_data_exist):
        super().__init__(root)
        self.root = root
        self.database_connection = db_connection
        self.database_name = database_name
        self.title("Affichage de la table")
        largeur = self.winfo_width()
        hauteur = self.winfo_height()
        #self.geometry(f"{largeur}x{hauteur}")
        self.geometry("800x680")
        self.state("zoomed" if self.state() != "zoomed" else "normal")
        self.columns = []

        if (table_data_exist):
            self.table_display_name, self.table_description = db_connection.lire_metadata_table(database_name)

            self.columns = self.database_connection.trouver_nom_colonnes(database_name, table_name)

            self.data = self.database_connection.obtenir_donnees(database_name, table_name)

        else :
            self.table_display_name = None
            self.table_description = None

            self.columns = self.database_connection.describe_table_columns_name(database_name, table_name)
            self.data = self.database_connection.describe_data(database_name, table_name)
            


        main = ttk.Frame(self,  padding=15)
        
        main.pack(
            fill="both",
            expand=True
        )
        
        ttk.Label(
            main,
            text="Nom de la table"
        ).pack(anchor="w")

        self.table_name = tk.StringVar()
        self.table_name.set(table_name)
        ttk.Entry(
            main,
            textvariable=self.table_name,
            width=40
        ).pack(anchor="w", pady=5)

        ttk.Label(
            main,
            text="Nom affiché (facultatif)"
        ).pack(anchor="w")

        self.display_name = tk.StringVar()
        self.display_name.set(self.table_display_name)
        ttk.Entry(
            main,
            textvariable=self.display_name,
            width=40
        ).pack(anchor="w", pady=5)

        ttk.Label(
            main,
            text="Description (facultative)"
        ).pack(anchor="w")

        self.description = tk.StringVar()
        self.description.set(self.table_description)
        ttk.Entry(
            main,
            textvariable=self.description,
            width=70
        ).pack(anchor="w", pady=5)


        # --------------------------------
        # Création du Treeview
        # --------------------------------
        self.tree = ttk.Treeview(
            main,
            columns=self.columns,
            show="headings"
        )

        # Configuration des colonnes
        for i, colonne in enumerate(self.columns):
            if colonne == None:
                colonne = "None"

            self.tree.heading(
                colonne,
                text=colonne.upper()
            )

            self.tree.column(
                colonne,
                minwidth=40,
                anchor="w"
            )
        print("COLONNES :", self.columns)
        print("NOMBRE DE COLONNES :", len(self.columns))
        
    

        # --------------------------------
        # Scrollbar verticale
        # --------------------------------

        vsb = ttk.Scrollbar(
            main,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=vsb.set
        )

        # --------------------------------
        # Scrollbar horizontale
        # --------------------------------

        hsb = ttk.Scrollbar(
            main,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            xscrollcommand=hsb.set
        )

        # --------------------------------
        # Placement avec GRID
        # --------------------------------
        self.tree.pack(fill="both", expand=True, pady=10)
        
        # --------------------------------
        # Configuration des colonnes
        # --------------------------------
      
        if self.data:
            # Affichage des données
            for ligne in self.data:
                valeurs = tuple(ligne)

                self.tree.insert(
                    "",
                    "end",
                    values=valeurs
                )

        ttk.Button(
            main,
            text="Créer la table",
        ).pack(anchor="e", pady=10)