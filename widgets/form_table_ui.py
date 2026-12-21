
import tkinter as tk
from tkinter import ttk, messagebox
import re

from widgets.theme import COLORS


class FormTableUI(tk.Toplevel):

    def __init__(
        self,
        parent,
        root,
        db_connection,
        database_name,
        table_name,
        liste_definitions_columns
    ):

        super().__init__(parent)

        self.configure(bg=COLORS["background"])

        # ================================================
        # PARAMETRES GENERAUX
        # ================================================

        self.root = root
        self.db_name = database_name
        self.table_name = table_name
        self.db_connection = db_connection

        self.title(f"Table : {table_name}")
        self.geometry("1000x500+550+120")
        self.minsize(500, 250)

        self.index = 0

        # ================================================
        # RECUPERATION DES COLONNES MYSQL
        # ================================================

        self.columns_name, data_types, columns_types = (
            db_connection.get_columns_types(
                database_name,
                table_name
            )
        )

        # Exclusion de la colonne ID AUTO_INCREMENT

        self.columns_insert = self.columns_name[1:]

        # ================================================
        # FRAME PRINCIPALE
        # ================================================

        container = ttk.Frame(self)

        container.pack(
            fill="both",
            expand=True
        )

        # ================================================
        # CANVAS
        # ================================================

        self.canvas = tk.Canvas(
            container,
            highlightthickness=0,
            bg=COLORS["background"]
        )

        # ================================================
        # SCROLLBARS
        # ================================================

        vsb = ttk.Scrollbar(
            container,
            orient="vertical",
            command=self.canvas.yview
        )

        hsb = ttk.Scrollbar(
            container,
            orient="horizontal",
            command=self.canvas.xview
        )

        self.canvas.configure(
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )

        self.canvas.grid(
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

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # ================================================
        # FRAME DEFILABLE
        # ================================================

        self.window = ttk.Frame(self.canvas)

        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.window,
            anchor="nw"
        )

        def update_scrollregion(event=None):

            self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )

        self.window.bind(
            "<Configure>",
            update_scrollregion
        )

        # ================================================
        # FRAME DES DONNEES
        # ================================================

        frame = ttk.Frame(self.window)

        frame.pack(
            fill="x",
            side="top",
            padx=20,
            pady=20
        )

        # ================================================
        # ENTETES DES COLONNES
        # ================================================

        entete = ttk.Frame(frame)

        entete.pack(
            side="top",
            fill="x",
            pady=(0, 6)
        )

        titre = ttk.Label(
            self.window,
            text="Formulaire pour remplir les données de la table",
            font=("Segoe UI", 12, "bold"),
            anchor="w"
        )

        titre.pack(
            side="top",
            fill="x",
            expand=False,
            padx=20,
            pady=(15, 0)
        )

        for column_name in self.columns_name:

            label = ttk.Label(
                entete,
                text=column_name,
                width=20,
                anchor="center",
                font=("Segoe UI", 10, "bold")
            )

            label.pack(
                side="left",
                padx=2
            )

        # ================================================
        # LIGNE DE SAISIE
        # ================================================

        ligne = ttk.Frame(frame)

        ligne.pack(
            side="top",
            fill="x"
        )

        # ================================================
        # LISTES DE REFERENCES
        # ================================================

        self.liste_widgets = []

        # Une seule liste pour toutes les variables :
        # StringVar pour Entry et Combobox
        # BooleanVar pour Checkbutton

        self.liste_variables = []

        # Liste facultative pour conserver les Combobox

        self.liste_combobox = []

        # ================================================
        # CHAMP ID
        # ================================================

        self.id_var = tk.StringVar(
            master=self,
            value="0"
        )

        self.id_Entry = ttk.Entry(
            ligne,
            textvariable=self.id_var,
            width=20,
            state="readonly"
        )

        self.id_Entry.pack(
            side="left",
            padx=2,
            fill="x"
        )

        # ================================================
        # CREATION DYNAMIQUE DES WIDGETS
        # ================================================

        for i in range(1, len(data_types)):

            data_type = data_types[i].upper()

            # --------------------------------------------
            # TYPE ENUM : COMBOBOX
            # --------------------------------------------

            if data_type == "ENUM":

                # Variable associée au Combobox

                variable = tk.StringVar(
                    master=self,
                    value=""
                )

                # Extraction des valeurs définies dans SQL

                enum_values = self._extraire_enum(
                    columns_types[i]
                )

                # Création du Combobox

                widget = ttk.Combobox(
                    ligne,
                    textvariable=variable,
                    width=20,
                    state="readonly"
                )

                # Affectation des valeurs SQL

                widget["values"] = enum_values

                if enum_values:
                    widget.current(0)

                # Conservation du widget

                self.liste_combobox.append(widget)

                # Gestion de la sélection utilisateur

                index_variable = len(self.liste_variables)

                widget.bind(
                    "<<ComboboxSelected>>",
                    lambda event,
                    v=variable,
                    idx=index_variable:
                        self._on_combobox_selected(v, idx)
                )

            # --------------------------------------------
            # TYPES BOOLEAN / TINYINT : CHECKBUTTON
            # --------------------------------------------

            elif data_type in ("TINYINT", "BOOLEAN"):

                variable = tk.BooleanVar(
                    master=self,
                    value=False
                )

                index_variable = len(self.liste_variables)

                widget = ttk.Checkbutton(
                    ligne,
                    variable=variable,
                    padding=(70, 0, 70, 0),
                    command=lambda v=variable, idx=index_variable:
                        self._on_cocher(v, idx)
                )

            # --------------------------------------------
            # AUTRES TYPES : ENTRY
            # --------------------------------------------

            else:

                variable = tk.StringVar(
                    master=self,
                    value=""
                )

                widget = ttk.Entry(
                    ligne,
                    textvariable=variable,
                    width=20
                )

            # --------------------------------------------
            # ENREGISTREMENT DES REFERENCES
            # --------------------------------------------

            self.liste_variables.append(variable)

            self.liste_widgets.append(widget)

            widget.pack(
                side="left",
                padx=2,
                fill="x"
            )

        # ================================================
        # BARRE DES BOUTONS FIXE EN BAS
        # ================================================

        footer = ttk.Frame(
            self,
            style="Card.TFrame",
            padding=(20, 12)
        )

        footer.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=(0, 12)
        )

        ttk.Separator(
            footer,
            orient="horizontal"
        ).pack(
            fill="x",
            pady=(0, 12)
        )

        # Conteneur des boutons alignés à droite

        buttons_frame = ttk.Frame(
            footer,
            style="Card.TFrame"
        )

        buttons_frame.pack(
            side="right"
        )

        # --------------------------------------------
        # BOUTON ANNULER : REINITIALISATION
        # --------------------------------------------

        self.btn_annuler = ttk.Button(
            buttons_frame,
            text="Annuler",
            command=self._reinitialiser_champs
        )

        self.btn_annuler.pack(
            side="left",
            padx=(0, 8),
            ipadx=12,
            ipady=5
        )

        # --------------------------------------------
        # BOUTON CONFIRMER : ENREGISTREMENT MYSQL
        # --------------------------------------------

        self.btn_enregistrer = ttk.Button(
            buttons_frame,
            text="Confirmer",
            command=self._enregistrer,
            style="Primary.TButton"
        )

        self.btn_enregistrer.pack(
            side="left",
            ipadx=12,
            ipady=5
        )

        # ================================================
        # ACTUALISATION INITIALE
        # ================================================

        self.update_idletasks()

        self.canvas.configure(
            scrollregion=self.canvas.bbox("all")
        )

        # ================================================
        # DEFILLEMENT AVEC LA MOLETTE
        # ================================================

        def on_mousewheel(event):

            self.canvas.yview_scroll(
                int(-event.delta / 120),
                "units"
            )

        self.canvas.bind_all(
            "<MouseWheel>",
            on_mousewheel
        )

        self.protocol(
            "WM_DELETE_WINDOW",
            self._fermer
        )

    # ====================================================
    # EXTRACTION DES VALEURS ENUM DEPUIS MYSQL
    # ====================================================

    def _extraire_enum(self, chaine):

        """
        Exemple :

        ENUM('A', 'B', 'C')

        Retourne :

        ['A', 'B', 'C']
        """

        if not chaine:
            return []

        # Recherche du contenu entre parenthèses

        m = re.search(
            r"\benum\s*\((.*)\)",
            chaine,
            re.IGNORECASE
        )

        if not m:
            return []

        contenu = m.group(1).strip()

        valeurs = []

        valeur = ""

        quote = None

        i = 0

        # Lecture caractère par caractère
        # pour ne pas découper les virgules
        # éventuellement présentes dans une valeur.

        while i < len(contenu):

            caractere = contenu[i]

            if quote is not None:

                if caractere == "\\" and i + 1 < len(contenu):

                    valeur += contenu[i + 1]
                    i += 2
                    continue

                elif caractere == quote:

                    # Gestion des apostrophes SQL doublées

                    if (
                        i + 1 < len(contenu)
                        and contenu[i + 1] == quote
                    ):

                        valeur += quote
                        i += 2
                        continue

                    else:

                        quote = None

                else:

                    valeur += caractere

            else:

                if caractere in ("'", '"'):

                    quote = caractere

                elif caractere == ",":

                    valeurs.append(valeur.strip())
                    valeur = ""

                else:

                    valeur += caractere

            i += 1

        # Ajout de la dernière valeur

        if valeur.strip() or contenu.endswith(","):
            valeurs.append(valeur.strip())

        return valeurs

    # ====================================================
    # GESTION DES CHECKBUTTON
    # ====================================================

    def _on_cocher(self, var, index):

        print(
            f"Checkbutton {index} : {var.get()}"
        )

    # ====================================================
    # GESTION DES COMBOBOX
    # ====================================================

    def _on_combobox_selected(self, var, index):

        valeur_selectionnee = var.get()

        print(
            f"Combobox {index} : {valeur_selectionnee}"
        )

    # ====================================================
    # RECUPERATION DES VALEURS DES WIDGETS
    # ====================================================

    def _recuperer_valeurs(self):

        liste_valeur_par_colonne = []

        for variable in self.liste_variables:

            valeur = variable.get()

            # --------------------------------------------
            # BOOLEAN
            # --------------------------------------------

            if isinstance(variable, tk.BooleanVar):

                valeur = int(valeur)

            # --------------------------------------------
            # STRINGVAR
            # --------------------------------------------

            elif isinstance(variable, tk.StringVar):

                valeur = valeur.strip()

            liste_valeur_par_colonne.append(
                str(valeur)
            )

        return liste_valeur_par_colonne

    # ====================================================
    # REINITIALISATION DES WIDGETS
    # ====================================================

    def _reinitialiser_champs(self):

        for variable in self.liste_variables:

            if isinstance(variable, tk.BooleanVar):

                variable.set(False)

            elif isinstance(variable, tk.StringVar):

                variable.set("")

    # ====================================================
    # ENREGISTREMENT MYSQL
    # ====================================================

    def _enregistrer(self):

        # --------------------------------------------
        # Recuperation des valeurs
        # --------------------------------------------

        liste_valeur_par_colonne = (
            self._recuperer_valeurs()
        )

        print("\n========== ENREGISTREMENT ==========")

        print(
            "Colonnes :",
            self.columns_insert
        )

        print(
            "Valeurs :",
            liste_valeur_par_colonne
        )

        # --------------------------------------------
        # Verification de coherence
        # --------------------------------------------

        if len(self.columns_insert) != len(
            liste_valeur_par_colonne
        ):

            messagebox.showerror(
                "Erreur",
                "Le nombre de colonnes ne correspond pas "
                "au nombre de valeurs.",
                parent=self
            )

            return

        # --------------------------------------------
        # Insertion dans MySQL
        # --------------------------------------------

        try:

            resultat = self.db_connection.insert_new_values(
                self.db_name,
                self.table_name,
                self.columns_insert,
                liste_valeur_par_colonne
            )

        except Exception as e:

            messagebox.showerror(
                "Erreur MySQL",
                f"Une erreur est survenue :\n{e}",
                parent=self
            )

            return

        # --------------------------------------------
        # Traitement du resultat
        # --------------------------------------------

        if resultat != -1:

            self.index += 1

            self.id_var.set(
                str(self.index)
            )

            self._reinitialiser_champs()

            messagebox.showinfo(
                "Succès",
                f"Le tuple a bien été enregistré "
                f"dans la table {self.table_name}.",
                parent=self
            )

            print("Insertion réussie.")

        else:

            messagebox.showerror(
                "Erreur",
                f"Le tuple n'a pas été enregistré "
                f"dans la table {self.table_name} !",
                parent=self
            )

            print("Échec de l'insertion.")

    # ====================================================
    # FERMETURE DE LA FENETRE
    # ====================================================

    def _fermer(self):

        self.unbind_all("<MouseWheel>")

        self.destroy()
