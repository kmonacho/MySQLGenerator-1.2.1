from tkinter import ttk
import tkinter as tk
import tkinter

from database.connection import DBConnection
from widgets.theme import COLORS



class TableUI(tkinter.Toplevel):

    def __init__(self, root, db_connection, database_name, table_name, table_data_exist):
        super().__init__(root)
        self.root = root
        self.configure(bg=COLORS["background"])
        self.database_connection = db_connection
        self.database_name = database_name
        self.title("Affichage de la table")

        # Fenêtre ouverte sur toute la grandeur de l'écran
        self.geometry(f"{self.winfo_screenwidth()}x{self.winfo_screenheight() - 80}+0+0")
        try:
            self.state("zoomed")
        except tk.TclError:
            try:
                self.attributes("-zoomed", True)
            except tk.TclError:
                pass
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


        # --------------------------------
        # Bandeau supérieur noir + liseré bleu
        # --------------------------------
        header = ttk.Frame(self, style="Header.TFrame", padding=(35, 20))
        header.pack(fill="x")

        ttk.Label(
            header,
            text=f"Table : {table_name}",
            style="HeaderTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text=f"Base de données : {database_name}",
            style="HeaderSubtitle.TLabel"
        ).pack(anchor="w")

        ttk.Frame(self, style="Accent.TFrame", height=4).pack(fill="x")

        # --------------------------------
        # Pied de page noir (bouton Quitter)
        # --------------------------------
        footer = ttk.Frame(self, style="Header.TFrame", padding=(35, 14))
        footer.pack(side="bottom", fill="x")

        main = ttk.Frame(self,  padding=30)

        main.pack(
            fill="both",
            expand=True
        )

        # --------------------------------
        # Carte blanche : informations de la table
        # --------------------------------
        card = ttk.Frame(main, style="Card.TFrame", padding=22)
        card.pack(fill="x")
        card.columnconfigure(0, weight=1)
        card.columnconfigure(1, weight=1)
        card.columnconfigure(2, weight=2)

        ttk.Label(
            card,
            text="Nom de la table",
            style="Card.TLabel",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=0, sticky="w")

        self.table_name = tk.StringVar()
        self.table_name.set(table_name)
        ttk.Entry(
            card,
            textvariable=self.table_name,
            width=40
        ).grid(row=1, column=0, sticky="ew", padx=(0, 15), pady=(4, 0))

        ttk.Label(
            card,
            text="Nom affiché (facultatif)",
            style="Card.TLabel",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=1, sticky="w")

        self.display_name = tk.StringVar()
        self.display_name.set(self.table_display_name or "")
        ttk.Entry(
            card,
            textvariable=self.display_name,
            width=40
        ).grid(row=1, column=1, sticky="ew", padx=(0, 15), pady=(4, 0))

        ttk.Label(
            card,
            text="Description (facultative)",
            style="Card.TLabel",
            font=("Segoe UI", 10, "bold")
        ).grid(row=0, column=2, sticky="w")

        self.description = tk.StringVar()
        self.description.set(self.table_description or "")
        ttk.Entry(
            card,
            textvariable=self.description,
            width=70
        ).grid(row=1, column=2, sticky="ew", pady=(4, 0))


        # --------------------------------
        # Conteneur du Treeview + scrollbars
        # --------------------------------
        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill="both", expand=True, pady=(22, 0))
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        # --------------------------------
        # Création du Treeview
        # --------------------------------
        self.tree = ttk.Treeview(
            tree_frame,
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

        # Lignes alternées pour une meilleure lisibilité
        self.tree.tag_configure("odd", background=COLORS["row_alt"])
        self.tree.tag_configure("even", background="#FFFFFF")


        # --------------------------------
        # Scrollbar verticale
        # --------------------------------

        vsb = ttk.Scrollbar(
            tree_frame,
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
            tree_frame,
            orient="horizontal",
            command=self.tree.xview
        )

        self.tree.configure(
            xscrollcommand=hsb.set
        )

        # --------------------------------
        # Placement avec GRID
        # --------------------------------
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        # --------------------------------
        # Configuration des colonnes
        # --------------------------------

        if self.data:
            # Affichage des données
            for n, ligne in enumerate(self.data):
                valeurs = tuple(ligne)

                self.tree.insert(
                    "",
                    "end",
                    values=valeurs,
                    tags=("odd" if n % 2 else "even",)
                )

        ttk.Button(
            footer,
            text="Quitter",
            command=self.destroy,
            style="Primary.TButton"
        ).pack(side="right")
