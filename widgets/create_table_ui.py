import tkinter as tk
from tkinter import ttk, messagebox
import re
import traceback

from widgets.column_dialog import ColumnDialog
from database.metadata_repository import MetadataRepository
from widgets.theme import COLORS


class CreateTableUI(tk.Toplevel):

    def __init__(self, parent, databaseConnection, database_name, liste_tables, index, on_created_table=None):
        super().__init__(parent)
        self.configure(bg=COLORS["background"])
        self.on_created_table = on_created_table
        self.database_connection = databaseConnection
        self.database_name = database_name
        self.columns = []
        self.liste_tables = liste_tables
        self.index = index
        self.metadata_repository = MetadataRepository(
            self.database_name
        )
        self.table_name2 = None
        self.title("Création d'une table")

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

        # ------------------------------------------------
        # Bandeau supérieur noir + liseré bleu
        # ------------------------------------------------
        header = ttk.Frame(self, style="Header.TFrame", padding=(35, 20))
        header.pack(fill="x")

        ttk.Label(
            header,
            text="Création d'une table",
            style="HeaderTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text=f"Base de données : {database_name}",
            style="HeaderSubtitle.TLabel"
        ).pack(anchor="w")

        ttk.Frame(self, style="Accent.TFrame", height=4).pack(fill="x")

        # ------------------------------------------------
        # Pied de page noir (bouton Créer la table)
        # ------------------------------------------------
        footer = ttk.Frame(self, style="Header.TFrame", padding=(35, 14))
        footer.pack(side="bottom", fill="x")

        main = ttk.Frame(self, padding=30)
        main.pack(fill="both", expand=True)

        # ------------------------------------------------
        # Carte blanche : informations générales
        # ------------------------------------------------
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

        ttk.Entry(
            card,
            textvariable=self.description,
            width=70
        ).grid(row=1, column=2, sticky="ew", pady=(4, 0))

        # ------------------------------------------------
        # Barre d'outils des colonnes
        # ------------------------------------------------
        toolbar = ttk.Frame(main)
        toolbar.pack(fill="x", pady=(22, 10))

        ttk.Label(
            toolbar,
            text="Colonnes de la table",
            font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=(0, 25))

        ttk.Button(
            toolbar,
            text="Ajouter une colonne",
            command=self.add_column,
            style="Primary.TButton"
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Modifier",
            command=self.edit_column
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Supprimer",
            command=self.delete_column,
            style="Danger.TButton"
        ).pack(side="left", padx=3)

        tree_frame = ttk.Frame(main)
        tree_frame.pack(fill="both", expand=True)
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            tree_frame,
            columns=(
                "name",
                "sql_type",
                "display_type",
                "visible",
                "editable"
            ),
            show="headings",
            height=15
        )

        headings = {
            "name": "Nom",
            "sql_type": "Type SQL",
            "display_type": "Affichage",
            "visible": "Visible",
            "editable": "Modifiable"
        }

        for column, heading in headings.items():
            self.tree.heading(column, text=heading)
            self.tree.column(column, width=140)

        # Lignes alternées
        self.tree.tag_configure("odd", background=COLORS["row_alt"])
        self.tree.tag_configure("even", background="#FFFFFF")

        vsb = ttk.Scrollbar(
            tree_frame,
            orient="vertical",
            command=self.tree.yview
        )
        self.tree.configure(yscrollcommand=vsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")

        ttk.Button(
            footer,
            text="Créer la table",
            command=self.create_table,
            style="Primary.TButton"
        ).pack(side="right")



    def add_column(self):
        dialog = ColumnDialog(parent=self)

        self.wait_window(dialog)

        if dialog.result:
            if any(
                column["name"].lower() == dialog.result["name"].lower()
                for column in self.columns
            ):
                messagebox.showerror(
                    "Erreur",
                    "Ce nom de colonne existe déjà.",
                    parent=self
                )
                return

            self.columns.append(dialog.result)
            self.refresh_columns()

    def edit_column(self):
        selection = self.tree.selection()

        if not selection:
            return

        item = selection[0]
        index = self.tree.index(item)

        dialog = ColumnDialog(
            self,
            existing=self.columns[index]
        )

        self.wait_window(dialog)

        if dialog.result:
            for other_index, column in enumerate(self.columns):
                if (
                    other_index != index
                    and column["name"].lower()
                    == dialog.result["name"].lower()
                ):
                    messagebox.showerror(
                        "Erreur",
                        "Ce nom de colonne existe déjà.",
                        parent=self
                    )
                    return

            self.columns[index] = dialog.result
            self.refresh_columns()

    def delete_column(self):
        selection = self.tree.selection()

        if not selection:
            return

        index = self.tree.index(selection[0])

        if messagebox.askyesno(
            "Confirmation",
            "Supprimer cette définition de colonne ?",
            parent=self
        ):
            del self.columns[index]
            self.refresh_columns()

    def refresh_columns(self):
        self.tree.delete(*self.tree.get_children())

        for n, column in enumerate(self.columns):
            self.tree.insert(
                "",
                "end",
                values=(
                    column["name"],
                    column["sql_type"],
                    column["display_type"],
                    "Oui" if column.get("visible", True) else "Non",
                    "Oui" if column.get("editable", True) else "Non"
                ),
                tags=("odd" if n % 2 else "even",)
            )

    def create_table(self):
        table_n = self.table_name.get().strip()
        if  table_n == "":
            messagebox.showerror(
                "Erreur",
                "Indiquez un nom de table.",
                parent=self
            )
            return

        else :
            display_name = self.display_name.get().strip()
            description= self.description.get().strip()
            self.liste_tables.append(table_n)
            self.index += 1
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", table_n):
                messagebox.showerror(
                    "Erreur",
                    "Nom de table invalide.",
                    parent=self
                )
                return

            if not self.columns:
                messagebox.showerror(
                    "Erreur",
                    "Ajoute au moins une colonne.",
                    parent=self
                )
                return

            if any(column["name"].lower() == "id" for column in self.columns):
                messagebox.showerror(
                    "Erreur",
                    "Le nom 'id' est réservé à l'identifiant automatique.",
                    parent=self
                )
                return

        # création de la base de donnée dans mySQl-server

            try:
                print(">>> Appel de create_metadata_tables")

                resultat = self.metadata_repository.create_metadata_tables(
                    self.columns,
                    self.liste_tables,
                    display_name,
                    description
                )

                print(">>> Résultat de create_metadata_tables :", resultat)
                resultat = self.metadata_repository.insert_values_in_metadata_tables(
                    self.columns,
                    self.liste_tables,
                    self.index,
                    self.database_name,
                    display_name,
                    description
                )

                if not resultat:
                    messagebox.showerror(
                        "Erreur",
                        "La création des tables a échoué.",
                        parent=self
                    )
                    return

                print(">>> Résultat de insert_values_in_metadata_tables :", resultat)
                if not resultat:
                    messagebox.showerror(
                        "Erreur",
                        "L'enredistrement a échoué.",
                        parent=self
                    )
                    return

                messagebox.showinfo(
                    "Succès",
                    f"La table '{table_n}' a été créée. L'enregistrement a réussit",
                    parent=self
                )

                if self.on_created_table:
                    self.on_created_table(self.liste_tables)

                self.index += 1

                self.destroy()


            except Exception as error:
                print("\n========== ERREUR CONNEXION MYSQL ==========")
                print(f"Message : {error}")
                print("\nPile d'exception complète :")
                traceback.print_exc()
                print("============================================\n")
                messagebox.showerror(
                    "Erreur",
                    f"Impossible de créer la table :\n{error}",
                    parent=self
                )
