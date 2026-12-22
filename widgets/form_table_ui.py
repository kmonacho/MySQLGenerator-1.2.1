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

        self.root = root
        self.db_name = database_name
        self.table_name = table_name
        self.db_connection = db_connection

        self.configure(bg=COLORS["background"])
        self.title(f"Table : {table_name}")

        # Récupération des colonnes et de leurs types depuis MySQL.
        self.columns_name, data_types, columns_types = (
            db_connection.get_columns_types(database_name, table_name)
        )

        # La première colonne est supposée être l'ID AUTO_INCREMENT.
        self.columns_insert = self.columns_name[1:]

        # Fenêtre agrandie, centrée et adaptée au nombre de colonnes.
        nb_colonnes = max(1, len(self.columns_name))
        largeur_ecran = self.winfo_screenwidth()
        hauteur_ecran = self.winfo_screenheight()

        largeur = min(
            max(850, 190 * nb_colonnes + 90),
            min(1400, largeur_ecran - 60)
        )
        hauteur = min(620, hauteur_ecran - 100)

        x = max((largeur_ecran - largeur) // 2, 0)
        y = max((hauteur_ecran - hauteur) // 2, 0)

        self.geometry(f"{largeur}x{hauteur}+{x}+{y}")
        self.minsize(650, 400)
        self.transient(parent)

        self.index = 1

        # ----------------------------------------------------
        # STRUCTURE PRINCIPALE
        # La zone de saisie est défilable.
        # La barre d'actions et Quitter restent visibles.
        # ----------------------------------------------------
        main_frame = ttk.Frame(self)
        main_frame.pack(fill="both", expand=True)

        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            content_frame,
            highlightthickness=0,
            bg=COLORS["background"]
        )

        vsb = ttk.Scrollbar(
            content_frame,
            orient="vertical",
            command=self.canvas.yview
        )
        hsb = ttk.Scrollbar(
            content_frame,
            orient="horizontal",
            command=self.canvas.xview
        )

        self.canvas.configure(
            yscrollcommand=vsb.set,
            xscrollcommand=hsb.set
        )

        self.canvas.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        content_frame.grid_rowconfigure(0, weight=1)
        content_frame.grid_columnconfigure(0, weight=1)

        self.window = ttk.Frame(self.canvas)
        self.window_id = self.canvas.create_window(
            (0, 0),
            window=self.window,
            anchor="nw"
        )

        def update_scrollregion(event=None):
            self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        self.window.bind("<Configure>", update_scrollregion)

        # ----------------------------------------------------
        # TITRE DU FORMULAIRE
        # ----------------------------------------------------
        titre = ttk.Label(
            self.window,
            text="Formulaire pour remplir les données de la table",
            font=("Segoe UI", 13, "bold"),
            anchor="w"
        )
        titre.pack(
            side="top",
            fill="x",
            padx=26,
            pady=(22, 16)
        )

        # ----------------------------------------------------
        # ENTETES ET CHAMPS DE SAISIE
        # ----------------------------------------------------
        frame = ttk.Frame(self.window)
        frame.pack(
            side="top",
            fill="x",
            padx=26,
            pady=(0, 14)
        )

        entete = ttk.Frame(frame)
        entete.pack(side="top", fill="x", pady=(0, 8))

        for column_name in self.columns_name:
            label = ttk.Label(
                entete,
                text=column_name,
                width=20,
                anchor="center",
                font=("Segoe UI", 10, "bold")
            )
            label.pack(side="left", padx=3)

        ligne = ttk.Frame(frame)
        ligne.pack(side="top", fill="x")

        self.liste_widgets = []
        self.liste_variables = []
        self.liste_combobox = []

        # Champ ID en lecture seule.
        self.id_var = tk.StringVar(master=self, value="1")

        self.id_Entry = ttk.Entry(
            ligne,
            textvariable=self.id_var,
            width=20,
            state="readonly"
        )
        self.id_Entry.pack(side="left", padx=3, fill="x")

        # Création dynamique des widgets selon les types MySQL.
        for i in range(1, len(data_types)):
            data_type = data_types[i].upper()

            if data_type == "ENUM":
                variable = tk.StringVar(master=self, value="")
                enum_values = self._extraire_enum(columns_types[i])

                widget = ttk.Combobox(
                    ligne,
                    textvariable=variable,
                    width=20,
                    state="readonly"
                )
                widget["values"] = enum_values

                if enum_values:
                    widget.current(0)

                self.liste_combobox.append(widget)

                index_variable = len(self.liste_variables)
                widget.bind(
                    "<<ComboboxSelected>>",
                    lambda event, v=variable, idx=index_variable:
                        self._on_combobox_selected(v, idx)
                )

            elif data_type in ("TINYINT", "BOOLEAN"):
                variable = tk.BooleanVar(master=self, value=False)

                index_variable = len(self.liste_variables)
                widget = ttk.Checkbutton(
                    ligne,
                    variable=variable,
                    padding=(70, 0, 70, 0),
                    command=lambda v=variable, idx=index_variable:
                        self._on_cocher(v, idx)
                )

            else:
                variable = tk.StringVar(master=self, value="")
                widget = ttk.Entry(
                    ligne,
                    textvariable=variable,
                    width=20
                )

            self.liste_variables.append(variable)
            self.liste_widgets.append(widget)

            widget.pack(side="left", padx=3, fill="x")

        # ----------------------------------------------------
        # BARRE D'ACTIONS SOUS LES CHAMPS
        # Annuler et Confirmer sont regroupés dans une barre.
        # ----------------------------------------------------
        actions_bar = ttk.Frame(
            self.window,
            style="Card.TFrame",
            padding=(18, 12)
        )
        actions_bar.pack(
            side="top",
            fill="x",
            padx=26,
            pady=(4, 20)
        )

        actions_buttons = ttk.Frame(
            actions_bar,
            style="Card.TFrame"
        )
        actions_buttons.pack(side="right")

        self.btn_annuler = ttk.Button(
            actions_buttons,
            text="Annuler",
            command=self._reinitialiser_champs
        )
        self.btn_annuler.pack(
            side="left",
            padx=(0, 10),
            ipadx=14,
            ipady=6
        )

        self.btn_enregistrer = ttk.Button(
            actions_buttons,
            text="Confirmer",
            command=self._enregistrer,
            style="Primary.TButton"
        )
        self.btn_enregistrer.pack(
            side="left",
            ipadx=14,
            ipady=6
        )

        # ----------------------------------------------------
        # BARRE INFÉRIEURE FIXE : QUITTER EN BAS À DROITE
        # ----------------------------------------------------
        bottom_bar = ttk.Frame(
            main_frame,
            style="Card.TFrame",
            padding=(22, 12)
        )
        bottom_bar.pack(
            side="bottom",
            fill="x",
            padx=16,
            pady=(0, 14)
        )

        ttk.Separator(
            bottom_bar,
            orient="horizontal"
        ).pack(
            side="top",
            fill="x",
            pady=(0, 12)
        )

        self.btn_quit = ttk.Button(
            bottom_bar,
            text="Quitter",
            command=self._fermer,
            padding=(22, 9)
        )
        self.btn_quit.pack(side="right")

        # ----------------------------------------------------
        # ACTUALISATION INITIALE
        # ----------------------------------------------------
        self.update_idletasks()
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

        # Défilement à la molette lorsque la souris est sur le Canvas.
        self.canvas.bind("<Enter>", self._activer_molette)
        self.canvas.bind("<Leave>", self._desactiver_molette)

        self.protocol("WM_DELETE_WINDOW", self._fermer)

    # ====================================================
    # GESTION DE LA MOLETTE
    # ====================================================

    def _activer_molette(self, event=None):
        self.bind_all("<MouseWheel>", self._on_mousewheel)
        self.bind_all("<Button-4>", self._on_mousewheel_linux)
        self.bind_all("<Button-5>", self._on_mousewheel_linux)

    def _desactiver_molette(self, event=None):
        self.unbind_all("<MouseWheel>")
        self.unbind_all("<Button-4>")
        self.unbind_all("<Button-5>")

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def _on_mousewheel_linux(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")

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

        # Lecture caractère par caractère pour préserver les virgules
        # éventuellement présentes dans une valeur ENUM.
        while i < len(contenu):
            caractere = contenu[i]

            if quote is not None:
                if caractere == "\\" and i + 1 < len(contenu):
                    valeur += contenu[i + 1]
                    i += 2
                    continue

                elif caractere == quote:
                    # Gestion des apostrophes SQL doublées.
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

        if valeur.strip() or contenu.endswith(","):
            valeurs.append(valeur.strip())

        return valeurs

    # ====================================================
    # GESTION DES CHECKBUTTON
    # ====================================================

    def _on_cocher(self, var, index):
        print(f"Checkbutton {index} : {var.get()}")

    # ====================================================
    # GESTION DES COMBOBOX
    # ====================================================

    def _on_combobox_selected(self, var, index):
        valeur_selectionnee = var.get()
        print(f"Combobox {index} : {valeur_selectionnee}")

    # ====================================================
    # RECUPERATION DES VALEURS DES WIDGETS
    # ====================================================

    def _recuperer_valeurs(self):
        liste_valeur_par_colonne = []

        for variable in self.liste_variables:
            valeur = variable.get()

            if isinstance(variable, tk.BooleanVar):
                valeur = int(valeur)
            elif isinstance(variable, tk.StringVar):
                valeur = valeur.strip()

            liste_valeur_par_colonne.append(str(valeur))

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
        liste_valeur_par_colonne = self._recuperer_valeurs()

        print("\n========== ENREGISTREMENT ==========")
        print("Colonnes :", self.columns_insert)
        print("Valeurs :", liste_valeur_par_colonne)

        # Vérification de cohérence.
        if len(self.columns_insert) != len(liste_valeur_par_colonne):
            messagebox.showerror(
                "Erreur",
                "Le nombre de colonnes ne correspond pas "
                "au nombre de valeurs.",
                parent=self
            )
            return

        # Insertion dans MySQL.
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

        # Traitement du résultat.
        if resultat != -1:
            self.index += 1
            self.id_var.set(str(self.index))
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
        self._desactiver_molette()
        self.destroy()
