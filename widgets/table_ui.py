from tkinter import ttk
import tkinter

from database.connection import DBConnection



class TableUI(tkinter.Toplevel):

    def __init__(self, root, db_connection, database_name, table_name):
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
        panneau = ttk.Frame(self)

        self.columns = self.database_connection.trouver_nom_colonnes(database_name, table_name)

        self.data = self.database_connection.obtenir_donnees(database_name, table_name)
        
        panneau.pack(
            fill="both",
            expand=True
        )

        # --------------------------------
        # Création du Treeview
        # --------------------------------
        self.tree = ttk.Treeview(
            panneau,
            columns=self.columns,
            show="headings"
        )

        # Configuration des colonnes
        for i, colonne in enumerate(self.columns):

            self.tree.heading(
                colonne,
                text=colonne.upper()
            )

            self.tree.column(
                colonne,
                minwidth=40,
                anchor="center"
            )
        print("COLONNES :", self.columns)
        print("NOMBRE DE COLONNES :", len(self.columns))
        
    

        # --------------------------------
        # Scrollbar verticale
        # --------------------------------

        vsb = ttk.Scrollbar(
            panneau,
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
            panneau,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            xscrollcommand=hsb.set
        )

        # --------------------------------
        # Placement avec GRID
        # --------------------------------

        self.tree.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vsb.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        hsb.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        panneau.grid_rowconfigure(0, weight=1)
        panneau.grid_columnconfigure(0, weight=1)

        # --------------------------------
        # Configuration des colonnes
        # --------------------------------
        print(self.data)
        if self.data:
            # Affichage des données
            for ligne in self.data:
                print("LIGNE :", ligne)
                print("NOMBRE DE VALEURS :", len(ligne))
                valeurs = tuple(ligne)

                print("Insertion :", valeurs)

                self.tree.insert(
                    "",
                    "end",
                    values=valeurs
                )