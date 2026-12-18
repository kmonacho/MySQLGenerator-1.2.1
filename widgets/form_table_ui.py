import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date



class FormTableUI(ttk.Frame):

    def __init__(self, parent, root, database_name, table_name):
        super().__init__(parent)
        columns_name = db_connection.trouver_nom_colonnes(database_name, table_name)
        columns_name.append("Action")
        self.root = root

        # --------------------------------
        # Panneau contenant le Treeview
        # --------------------------------

        panneau = ttk.Frame(self)

        panneau.pack(
            fill="both",
            expand=True
        )

        # --------------------------------
        # Création du Treeview
        # --------------------------------
       
        
        self.tree = ttk.Treeview(
            panneau,
            columns=columns_name,
            show="headings"
        )

        # Configuration des colonnes
        for i, colonne in enumerate(columns_name):

            self.tree.heading(
                colonne,
                text=colonne.upper()
            )

            self.tree.column(
                colonne,
                width=150,
                minwidth=80,
                anchor="center"
            )
        print("COLONNES :", columns_name)
        print("NOMBRE DE COLONNES :", len(columns_name))
        
    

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
        btn_enregistrer = tk.Button(self.tree.bbox, text="Enregistrer", command=self._enregistrer)
        data = []
        for i, case in columns_name:
            if i < (len(columns_name)-1) :
                data.append(" ")
        else:
            data.append(btn_enregistrer)

        if data:
            # Affichage des données
            for ligne in data:
                print("LIGNE :", ligne)
                print("NOMBRE DE VALEURS :", len(ligne))
                valeurs = tuple(ligne)

                print("Insertion :", valeurs)

                self.tree.insert(
                    "",
                    "end",
                    values=valeurs
                )
        def _enregistrer(self):
            pass