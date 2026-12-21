
import tkinter as tk
from tkinter import ttk, messagebox

from widgets.column_definition import ColumnDefinition
from widgets.theme import COLORS


SQL_TYPES = [
    "VARCHAR",
    "TEXT",
    "MEDIUMTEXT",
    "LONGTEXT",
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

        self.configure(bg=COLORS["background"])
        self.title("Définition d'une colonne")

        # Dimensions de la fenêtre
        self.geometry("980x790")
        self.minsize(650, 500)
        self.resizable(True, True)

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

        # ==================================================
        # EN-TÊTE FIXE
        # ==================================================

        header = ttk.Frame(
            self,
            style="Header.TFrame",
            padding=(30, 20)
        )
        header.pack(fill="x", side="top")

        ttk.Label(
            header,
            text="Définition d'une colonne",
            style="HeaderTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            header,
            text=(
                "Type SQL, contraintes, affichage et "
                "configuration des listes déroulantes"
            ),
            style="HeaderSubtitle.TLabel"
        ).pack(anchor="w")

        ttk.Frame(
            self,
            style="Accent.TFrame",
            height=4
        ).pack(fill="x", side="top")

        # ==================================================
        # ZONE CENTRALE AVEC SCROLLBAR VERTICALE
        # ==================================================

        scroll_container = ttk.Frame(
            self,
            style="TFrame"
        )

        scroll_container.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=(15, 10)
        )

        # Canvas contenant le formulaire
        canvas = tk.Canvas(
            scroll_container,
            bg=COLORS["background"],
            highlightthickness=0,
            borderwidth=0
        )

        canvas.pack(
            side="left",
            fill="both",
            expand=True
        )

        # Scrollbar verticale
        scrollbar = ttk.Scrollbar(
            scroll_container,
            orient="vertical",
            command=canvas.yview
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        canvas.configure(
            yscrollcommand=scrollbar.set
        )

        # Cadre intérieur du Canvas
        main = ttk.Frame(
            canvas,
            style="Card.TFrame",
            padding=(34, 26)
        )

        canvas_window = canvas.create_window(
            (0, 0),
            window=main,
            anchor="nw"
        )

        # Actualisation automatique de la zone de défilement
        def update_scroll_region(event=None):
            canvas.configure(
                scrollregion=canvas.bbox("all")
            )

        main.bind(
            "<Configure>",
            update_scroll_region
        )

        # Le formulaire prend toujours toute la largeur disponible
        def update_canvas_width(event):
            canvas.itemconfigure(
                canvas_window,
                width=event.width
            )

        canvas.bind(
            "<Configure>",
            update_canvas_width
        )

        # ==================================================
        # DÉFILEMENT À LA MOLETTE
        # ==================================================

        def scroll_mousewheel(event):
            if event.delta:
                canvas.yview_scroll(
                    int(-event.delta / 120),
                    "units"
                )
            return "break"

        def scroll_mousewheel_linux_up(event):
            canvas.yview_scroll(-1, "units")
            return "break"

        def scroll_mousewheel_linux_down(event):
            canvas.yview_scroll(1, "units")
            return "break"

        def bind_mousewheel(widget):

            widget.bind(
                "<MouseWheel>",
                scroll_mousewheel,
                add="+"
            )

            widget.bind(
                "<Button-4>",
                scroll_mousewheel_linux_up,
                add="+"
            )

            widget.bind(
                "<Button-5>",
                scroll_mousewheel_linux_down,
                add="+"
            )

            for child in widget.winfo_children():
                bind_mousewheel(child)

        # ==================================================
        # CONSTRUCTION DU FORMULAIRE
        # ==================================================

        row = 0

        def add_entry(label, variable):
            nonlocal row

            ttk.Label(
                main,
                text=label,
                style="Card.TLabel"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                pady=6,
                padx=(0, 25)
            )

            ttk.Entry(
                main,
                textvariable=variable,
                width=48
            ).grid(
                row=row,
                column=1,
                sticky="ew",
                pady=6
            )

            row += 1

        def add_combo(label, variable, values):
            nonlocal row

            ttk.Label(
                main,
                text=label,
                style="Card.TLabel"
            ).grid(
                row=row,
                column=0,
                sticky="w",
                pady=6,
                padx=(0, 25)
            )

            ttk.Combobox(
                main,
                textvariable=variable,
                values=values,
                state="readonly",
                width=45
            ).grid(
                row=row,
                column=1,
                sticky="ew",
                pady=6
            )

            row += 1

        # --------------------------------------------------
        # IDENTITÉ DE LA COLONNE
        # --------------------------------------------------

        ttk.Label(
            main,
            text="IDENTITÉ DE LA COLONNE",
            style="CardSection.TLabel"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 8)
        )

        row += 1

        add_entry(
            "Nom de la colonne",
            self.name
        )

        add_combo(
            "Type SQL",
            self.sql_type,
            SQL_TYPES
        )

        add_combo(
            "Type d'affichage",
            self.display_type,
            DISPLAY_TYPES
        )

        add_entry(
            "Longueur VARCHAR",
            self.length
        )

        add_entry(
            "Valeur par défaut",
            self.default
        )

        ttk.Separator(
            main
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=15
        )

        row += 1

        # --------------------------------------------------
        # CONTRAINTES ET VISIBILITÉ
        # --------------------------------------------------

        ttk.Label(
            main,
            text="CONTRAINTES ET VISIBILITÉ",
            style="CardSection.TLabel"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 8)
        )

        row += 1

        ttk.Checkbutton(
            main,
            text="Valeur unique",
            variable=self.unique,
            style="Card.TCheckbutton"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=4
        )

        row += 1

        ttk.Checkbutton(
            main,
            text="Champ obligatoire (NOT NULL)",
            variable=self.not_null,
            style="Card.TCheckbutton"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=4
        )

        row += 1

        ttk.Checkbutton(
            main,
            text="Visible dans le tableau",
            variable=self.visible,
            style="Card.TCheckbutton"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=4
        )

        row += 1

        ttk.Checkbutton(
            main,
            text="Modifiable",
            variable=self.editable,
            style="Card.TCheckbutton"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=4
        )

        row += 1

        ttk.Separator(
            main
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=15
        )

        row += 1

        # --------------------------------------------------
        # CONFIGURATION DES LISTES DÉROULANTES
        # --------------------------------------------------

        ttk.Label(
            main,
            text="CONFIGURATION DES LISTES DÉROULANTES",
            style="CardSection.TLabel"
        ).grid(
            row=row,
            column=0,
            columnspan=2,
            sticky="w",
            pady=(0, 8)
        )

        row += 1

        add_combo(
            "Source de la liste",
            self.source_type,
            ["manual", "sql", "dependent"]
        )

        add_entry(
            "Valeurs manuelles (;)",
            self.manual_values
        )

        add_entry(
            "Table source",
            self.source_table
        )

        add_entry(
            "Champ affiché",
            self.display_field
        )

        add_entry(
            "Champ valeur",
            self.value_field
        )

        add_entry(
            "Champ de dépendance",
            self.depends_on
        )

        # Configuration de la colonne de saisie
        main.columnconfigure(
            1,
            weight=1
        )

        # Activation du défilement sur tous les composants
        bind_mousewheel(main)
        bind_mousewheel(canvas)

        # ==================================================
        # BARRE DE BOUTONS FIXE EN BAS DE LA FENÊTRE
        # ==================================================

        footer = ttk.Frame(
            self,
            style="Card.TFrame",
            padding=(24, 14)
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=20,
            pady=(0, 15)
        )

        ttk.Separator(
            footer,
            orient="horizontal"
        ).pack(
            fill="x",
            pady=(0, 12)
        )

        buttons = ttk.Frame(
            footer,
            style="Card.TFrame"
        )

        buttons.pack(
            side="right"
        )

        ttk.Button(
            buttons,
            text="Annuler",
            command=self.destroy
        ).pack(
            side="left",
            padx=5,
            ipadx=12,
            ipady=5
        )

        ttk.Button(
            buttons,
            text="Confirmer",
            command=self.validate,
            style="Primary.TButton"
        ).pack(
            side="left",
            padx=5,
            ipadx=12,
            ipady=5
        )

        # Actualisation initiale de la zone de défilement
        self.after_idle(update_scroll_region)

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
                "Erreur",
                "Le nom de la colonne est obligatoire.",
                parent=self
            )
            return

        import re

        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", name):
            messagebox.showerror(
                "Erreur",
                "Nom de colonne SQL invalide.",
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
                    "Erreur",
                    "Longueur VARCHAR invalide.",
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
