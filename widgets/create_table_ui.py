
import tkinter as tk
from tkinter import ttk, messagebox
import re
import traceback

from widgets.column_dialog import ColumnDialog
from database.metadata_repository import MetadataRepository


class CreateTableUI(tk.Toplevel):

    def __init__(self, parent, databaseConnection, database_name, liste_tables, index, on_created_table=None):
        super().__init__(parent)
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
        largeur = self.winfo_width()
        hauteur = self.winfo_height()
        self.geometry(f"{largeur}x{hauteur}")
        self.state("zoomed" if self.state() != "zoomed" else "normal")
        self.columns = []

        main = ttk.Frame(self, padding=15)
        main.pack(fill="both", expand=True)

        ttk.Label(
            main,
            text="Nom de la table"
        ).pack(anchor="w")

        self.table_name = tk.StringVar()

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

        ttk.Entry(
            main,
            textvariable=self.description,
            width=70
        ).pack(anchor="w", pady=5)

        toolbar = ttk.Frame(main)
        toolbar.pack(fill="x", pady=10)

        ttk.Button(
            toolbar,
            text="Ajouter une colonne",
            command=self.add_column
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Modifier",
            command=self.edit_column
        ).pack(side="left", padx=3)

        ttk.Button(
            toolbar,
            text="Supprimer",
            command=self.delete_column
        ).pack(side="left", padx=3)

        self.tree = ttk.Treeview(
            main,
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

        self.tree.pack(fill="both", expand=True, pady=10)

        ttk.Button(
            main,
            text="Créer la table",
            command=self.create_table
        ).pack(anchor="e", pady=10)
       
       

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

        for column in self.columns:
            self.tree.insert(
                "",
                "end",
                values=(
                    column["name"],
                    column["sql_type"],
                    column["display_type"],
                    "Oui" if column.get("visible", True) else "Non",
                    "Oui" if column.get("editable", True) else "Non"
                )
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