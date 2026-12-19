import tkinter as tk
from tkinter import ttk, messagebox
import traceback
from database.connection import DBConnection
from widgets.table_ui import TableUI
from widgets.create_table_ui import CreateTableUI
from widgets.form_table_ui import FormTableUI


class UI:

    def __init__(self, root):

        self.root = root
        self.panneau = tk.Frame(root)
        self.panneau.pack(fill="both", expand=True)

        self.root.title("UI base de données MySQL")

        # Poids égaux → largeur et hauteur strictement identiques$
       
        self.panneau.rowconfigure(0, weight=1, minsize=300)
        self.panneau.columnconfigure(0, weight=1, minsize=300)  # largeur min 400 px
        self.panneau.columnconfigure(1, weight=1, minsize=300)
        self.spanneauG = tk.Frame(self.panneau, background="#555555")
        self.spanneauD = tk.Frame(self.panneau, background="#aaaaaa")

        # Même ligne (0), colonnes 0 et 1, remplissage complet
        self.spanneauG.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=5)
        self.spanneauD.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=5)

        # initialisation des variables
        self.db_connection = DBConnection()
        self.liste_tables = []
        self.index = -1
        
        # barre des menus
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        # 2. Créer un sous-menu "Fichier"
        menu_fichier = tk.Menu(menubar, tearoff=0)  # tearoff=0 supprime le pointillé de détachement

        menu_fichier.add_command(label="Nouvelle base de données",accelerator="Ctrl+N", command=self._creer_bd)
        menu_fichier.add_command(label="Ouvrir une base de données", accelerator="Ctrl+O", command=self._ouvrir_bd)
        menu_fichier.add_separator()  # ligne de séparation
        menu_fichier.add_command(label="Quitter", accelerator="Ctrl+Z", command=root.quit)

        # 3. Créer un sous-menu "Édition"
        menu_action = tk.Menu(menubar, tearoff=0)

        menu_action.add_command(label="Voir les bases de données", accelerator="Ctrl+D", command=self._ouvrir_bd)
        menu_action.add_command(label="Se connecter", accelerator="Ctrl+C", command=self._load_databases)
        menu_action.add_command(label="Afficher la table", accelerator="Ctrl+A", command=self._show_table_data)
        menu_action.add_command(label="Créer une base de données", accelerator="Ctrl+R", command=self._build_frame_creer)
        menu_action.add_command(label="Créer une table", accelerator="Ctrl+C", command=self._create_new_table)
        menu_action.add_command(label="Insérer de données dans la table", accelerator="Ctrl+A", command=self._insert_new_values)
        menu_action.add_command(label="Insérer de données dans la table", accelerator="Ctrl+A", command=self._show_tables)

        # 4. Créer un sous-menu "Aide" avec une sous-sous-menu (cascade)
        menu_aide = tk.Menu(menubar, tearoff=0)

        menu_aide_raccourcis = tk.Menu(menu_aide, tearoff=0)
        menu_aide_raccourcis.add_command(label="Ctrl+O → Ouvrir", command=lambda: None)
        menu_aide_raccourcis.add_command(label="Ctrl+S → Sauvegarder", command=lambda: None)

        menu_aide.add_cascade(label="Raccourcis", menu=menu_aide_raccourcis)
        menu_aide.add_separator()
        menu_aide.add_command(label="À propos", command=lambda: messagebox.showinfo("À propos", "Mon application v1.0"))

        # 5. Ajouter les sous-menus à la barre
        menubar.add_cascade(label="Fichier", menu=menu_fichier)
        menubar.add_cascade(label="Édition", menu=menu_action)
        menubar.add_cascade(label="Aide", menu=menu_aide)


        # --- Boutons gauche ---
        self.btn_ouvrir_bd = tk.Button(
            self.spanneauG,
            text="Ouvrir une base de données",
            command=self._ouvrir_bd,
            padx=10, pady=10
        )
        self.btn_ouvrir_bd.pack(padx=10, pady=10)

        self.btn_creer_bd = tk.Button(
            self.spanneauG,
            text="Créer une base de données",
            command=self._creer_bd,
            padx=10, pady=10
        )
        self.btn_creer_bd.pack(padx=10, pady=10)

        # --- Deux sous-conteneurs dans spanneauD ---
        self.frame_ouvrir = tk.Frame(self.spanneauD)
        self.frame_creer = tk.Frame(self.spanneauD)

        self._build_frame_ouvrir()
        self._build_frame_creer()

        # Afficher le panneau "ouvrir" par défaut
        self.frame_ouvrir.pack(fill="both", expand=True, padx=5, pady=5)

    def _build_frame_ouvrir(self):
        """Construit les widgets du panneau 'Ouvrir une BD'."""
        ttk.Label(
            self.frame_ouvrir,
            text="Sélectionner ou créer une base de données"
        ).pack(pady=5)

        self.database_var = tk.StringVar()
        self.database_combo = ttk.Combobox(
            self.frame_ouvrir,
            textvariable=self.database_var,
            width=35
        )
        self.database_combo.pack(padx=10, pady=15)

        ttk.Button(
            self.frame_ouvrir,
            text="Actualiser les bases",
            command=self._load_databases
        ).pack(pady=5)

        ttk.Button(
            self.frame_ouvrir,
            text="Se connecter",
            command=self._show_tables
        ).pack(pady=5)

        ttk.Label(
            self.frame_ouvrir,
            text="Sélectionner une table :"
        ).pack()

        self.table_name = tk.StringVar()
        self.tables_combo = ttk.Combobox(
            self.frame_ouvrir,
            textvariable=self.table_name,
            width=35
        )
        self.tables_combo.pack(padx=10, pady=15)

        btn_afficher = ttk.Button(
            self.frame_ouvrir,
            text="Afficher la table choisie",
            command=self._show_table_data
        )
        btn_afficher.pack(pady=5)

    def _build_frame_creer(self):
        """Construit les widgets du panneau 'Créer une BD'."""
        ttk.Label(self.frame_creer, text="Ou créer une nouvelle base").pack()

        self.new_database = ttk.Entry(self.frame_creer, width=38)
        self.new_database.pack(pady=8)

        ttk.Label(self.frame_creer, text="Et, créer de nouvelles tables").pack()

        ttk.Button(
            self.frame_creer,
            text="Créer la Table",
            command=self._create_new_table
        ).pack(pady=5)

        self.table_var = tk.StringVar()
        self.new_table_combo = ttk.Combobox(
            self.frame_creer,
            textvariable=self.table_var,
            width=35
        )
        self.new_table_combo.pack(pady=10)

        ttk.Button(
            self.frame_creer,
            text="Insérer des valeurs",
            command=self._insert_new_values
        ).pack(side="left", pady=5)

        ttk.Button(
            self.frame_creer,
            text="Afficher la nouvelle table",
            command=self._show_new_table
        ).pack(side="right", pady=5)

    def _ouvrir_bd(self):
        """Affiche le panneau 'Ouvrir' et masque celui de 'Créer'."""
        self.frame_creer.pack_forget()
        self.frame_ouvrir.pack(fill="both", expand=True, padx=5, pady=5)

    def _creer_bd(self):
        """Affiche le panneau 'Créer' et masque celui d' 'Ouvrir'."""
        self.frame_ouvrir.pack_forget()
        self.frame_creer.pack(fill="both", expand=True, padx=5, pady=5)

    def _load_databases(self):
       values_combo_db = self.db_connection.lister_nom_bd()
       self.database_combo["values"] = values_combo_db
       self.database_combo.current(0)


    def _show_tables(self):
        self.nom_db = self.database_combo.get()
        print("ds _show_tables, self.nom_db : ", self.nom_db)
        nom_tables = self.db_connection.lister_nom_tables(self.nom_db)
        self.tables_combo["values"]= nom_tables
        self.tables_combo.current(0)

    def _show_table_data(self):
        nom_db = self.database_combo.get()
        nom_table = self.tables_combo.get()
        if not nom_db :
            messagebox.showerror(
                "Erreur", "Choisissez une base de données !",
                parent=self
            )
            return
        if not nom_table:
            messagebox.showerror(
                "Erreur", "Choisissez une table !",
                parent=self
            )
            return
        parent = self.spanneauD.master
        self.table_ui = TableUI(parent, self.db_connection, nom_db, nom_table, True)

    

    def _create_new_table(self):
        self.nom_db = self.new_database.get().strip()
        print("ds _create_new_table, self.nom_db : ", self.nom_db)
        
        if not self.nom_db :
            messagebox.showerror(
                "Erreur", "Choisissez une base de données !",
                parent=self
            )
            return
        parent = self.spanneauD.master
        self.table_ui = CreateTableUI(parent, self.db_connection,  self.nom_db, self.liste_tables, self.index, on_created_table=self.save_new_data_created)

    def save_new_data_created(self, liste_tables_name):
        self.liste_tables = liste_tables_name
        self.index +=1
        self.new_table_combo["values"]= liste_tables_name
        self.new_table_combo.current(0)
       

    def _insert_new_values(self):
        self.nom_db = self.new_database.get().strip()
        self.table_name = self.new_table_combo.get()
        parent =  parent = self.spanneauD.master
        liste_definitions_columns = self.db_connection.obtenir_donnees(self.nom_db, "app_columns")
        form_insertion_data = FormTableUI( parent, self.root, self.db_connection, self.nom_db, self.table_name, liste_definitions_columns)

    def _show_new_table(self):
        
        self.nom_db = self.new_database.get().strip()
        table_name = self.new_table_combo.get()
        print("ds _create_new_table, self.nom_db : ", self.nom_db)
        if not self.nom_db :
            messagebox.showerror(
                "Erreur", "Choisissez une base de données !",
                parent=self
            )
            return
        data = self.db_connection.obtenir_donnees(self.nom_db, table_name)
        parent = self.spanneauD.master
        if data :
            table_data_exist = True 
        else :
            table_data_exist = False
        self.table_ui = TableUI(parent, self.db_connection, self.nom_db, table_name, table_data_exist )

if __name__ == "__main__":
    fenetre = tk.Tk()
    app = UI(fenetre)
    fenetre.mainloop()
