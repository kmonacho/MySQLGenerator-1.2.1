
import tkinter as tk
from tkinter import ttk, messagebox

from widgets.column_definition import ColumnDefinition


SQL_TYPES = [
    "VARCHAR",
    "TEXT",
    "MEDIUMTEXT",
    "LONGTEXT"
    "INT",
    "DOUBLE",
    "ENUM",
    "BOOLEAN",
    "DATE",
    "BLOB",
    "MEDIUMBLOB",
    "LONGBLOB"
]

DISPLAY_TYPES = [
    "text",
    "integer",
    "decimal",
    "checkbox",
    "calendar",
    "combobox",
    "dependent_combobox",
    "action"
]


class ColumnDialog(tk.Toplevel):

    def __init__(self, parent, existing=None):
        super().__init__(parent)

        self.title("Définition d'une colonne")
        self.geometry("570x720")
        self.resizable(False, True)

        self.result = None
        self.existing = existing or {}

        self.name = tk.StringVar()
        self.sql_type = tk.StringVar(value="VARCHAR")
        self.display_type = tk.StringVar(value="text")
        self.length = tk.StringVar(value="100")
        self.default = tk.StringVar()

        self.unique = tk.BooleanVar()
        self.not_null = tk.BooleanVar()
        self.visible = tk.BooleanVar(value=True)
        self.editable = tk.BooleanVar(value=True)

        self.source_type = tk.StringVar(value="manual")
        self.manual_values = tk.StringVar()
        self.source_table = tk.StringVar()
        self.display_field = tk.StringVar()
        self.value_field = tk.StringVar()
        self.depends_on = tk.StringVar()

        self._build_ui()

        if existing:
            self.load_existing(existing)

        self.transient(parent)
        self.grab_set()

    def _build_ui(self):
        main = ttk.Frame(self, padding=15)
        main.pack(fill="both", expand=True)

        row = 0

        def add_entry(label, variable):
            nonlocal row

            ttk.Label(main, text=label).grid(
                row=row, column=0, sticky="w", pady=5
            )

            ttk.Entry(
                main, textvariable=variable, width=35
            ).grid(row=row, column=1, sticky="ew", pady=5)

            row += 1

        def add_combo(label, variable, values):
            nonlocal row

            ttk.Label(main, text=label).grid(
                row=row, column=0, sticky="w", pady=5
            )

            ttk.Combobox(
                main,
                textvariable=variable,
                values=values,
                state="readonly",
                width=32
            ).grid(row=row, column=1, sticky="ew", pady=5)

            row += 1

        add_entry("Nom de la colonne", self.name)
        add_combo("Type SQL", self.sql_type, SQL_TYPES)
        add_combo("Type d'affichage", self.display_type, DISPLAY_TYPES)
        add_entry("Longueur VARCHAR", self.length)
        add_entry("Valeur par défaut", self.default)

        ttk.Separator(main).grid(
            row=row, column=0, columnspan=2,
            sticky="ew", pady=10
        )
        row += 1

        ttk.Checkbutton(
            main, text="Valeur unique",
            variable=self.unique
        ).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1

        ttk.Checkbutton(
            main, text="Champ obligatoire (NOT NULL)",
            variable=self.not_null
        ).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1

        ttk.Checkbutton(
            main, text="Visible dans le tableau",
            variable=self.visible
        ).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1

        ttk.Checkbutton(
            main, text="Modifiable",
            variable=self.editable
        ).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1

        ttk.Separator(main).grid(
            row=row, column=0, columnspan=2,
            sticky="ew", pady=10
        )
        row += 1

        ttk.Label(
            main, text="Configuration des listes déroulantes",
            font=("Arial", 10, "bold")
        ).grid(row=row, column=0, columnspan=2, sticky="w")
        row += 1

        add_combo(
            "Source de la liste",
            self.source_type,
            ["manual", "sql", "dependent"]
        )

        add_entry("Valeurs manuelles (;)", self.manual_values)
        add_entry("Table source", self.source_table)
        add_entry("Champ affiché", self.display_field)
        add_entry("Champ valeur", self.value_field)
        add_entry("Champ de dépendance", self.depends_on)

        buttons = ttk.Frame(main)
        buttons.grid(
            row=row, column=0, columnspan=2,
            sticky="e", pady=20
        )

        ttk.Button(
            buttons, text="Annuler",
            command=self.destroy
        ).pack(side="left", padx=5)

        ttk.Button(
            buttons, text="Valider",
            command=self.validate
        ).pack(side="left", padx=5)

        main.columnconfigure(1, weight=1)

    def load_existing(self, definition):
        self.name.set(definition.get("name", ""))
        self.sql_type.set(definition.get("sql_type", "VARCHAR"))
        self.display_type.set(definition.get("display_type", "text"))
        self.length.set(str(definition.get("length") or 100))
        self.default.set(
            "" if definition.get("default_value") is None
            else str(definition["default_value"])
        )

        constraints = definition.get("constraints") or {}

        self.unique.set(constraints.get("unique", False))
        self.not_null.set(constraints.get("not_null", False))

        self.visible.set(definition.get("visible", True))
        self.editable.set(definition.get("editable", True))

        options = definition.get("options") or {}

        self.source_type.set(options.get("source_type", "manual"))

        self.manual_values.set(
            ";".join(map(str, options.get("values", [])))
        )

        self.source_table.set(options.get("source_table", ""))
        self.display_field.set(options.get("display_field", ""))
        self.value_field.set(options.get("value_field", ""))
        self.depends_on.set(options.get("depends_on", ""))

    def validate(self):
        name = self.name.get().strip()

        if not name:
            messagebox.showerror(
                "Erreur", "Le nom de la colonne est obligatoire.",
                parent=self
            )
            return

        import re

        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name):
            messagebox.showerror(
                "Erreur", "Nom de colonne SQL invalide.",
                parent=self
            )
            return

        sql_type = self.sql_type.get()
        display_type = self.display_type.get()

        length = None

        if sql_type == "VARCHAR":
            try:
                length = int(self.length.get())

                if not 1 <= length <= 65535:
                    raise ValueError()

            except ValueError:
                messagebox.showerror(
                    "Erreur", "Longueur VARCHAR invalide.",
                    parent=self
                )
                return

        if sql_type == "DATE" and display_type != "calendar":
            messagebox.showerror(
                "Erreur",
                "Le type DATE doit utiliser l'affichage calendar.",
                parent=self
            )
            return

        if sql_type == "BOOLEAN" and display_type != "checkbox":
            messagebox.showerror(
                "Erreur",
                "Le type BOOLEAN doit utiliser une checkbox.",
                parent=self
            )
            return

        if display_type == "dependent_combobox":
            self.source_type.set("dependent")

        if display_type in ("combobox", "dependent_combobox"):
            source = self.source_type.get()

            if source == "manual":
                values = [
                    value.strip()
                    for value in self.manual_values.get().split(";")
                    if value.strip()
                ]

                if not values:
                    messagebox.showerror(
                        "Erreur",
                        "Saisis au moins une valeur manuelle.",
                        parent=self
                    )
                    return

            else:
                if not all([
                    self.source_table.get().strip(),
                    self.display_field.get().strip(),
                    self.value_field.get().strip()
                ]):
                    messagebox.showerror(
                        "Erreur",
                        "La table source et les deux champs sont obligatoires.",
                        parent=self
                    )
                    return

                if source == "dependent" and not self.depends_on.get().strip():
                    messagebox.showerror(
                        "Erreur",
                        "Le champ de dépendance est obligatoire.",
                        parent=self
                    )
                    return

                values = []

        else:
            values = []

        if display_type == "dependent_combobox":
            self.source_type.set("dependent")

        self.result = {
            "name": name,
            "sql_type": sql_type,
            "length": length,
            "display_type": display_type,
            "options": {
                "source_type": self.source_type.get(),
                "values": values,
                "source_table": self.source_table.get().strip(),
                "display_field": self.display_field.get().strip(),
                "value_field": self.value_field.get().strip(),
                "depends_on": self.depends_on.get().strip()
            },
            "constraints": {
                "unique": self.unique.get(),
                "not_null": self.not_null.get()
            },
            "default_value": self.default.get() or None,
            "visible": self.visible.get(),
            "editable": self.editable.get()
        }

        self.destroy()
