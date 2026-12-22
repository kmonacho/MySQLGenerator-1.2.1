import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import traceback
from database.connection import DBConnection
from widgets.table_ui import TableUI
from widgets.create_table_ui import CreateTableUI
from widgets.form_table_ui import FormTableUI
from widgets.theme import COLORS


class UI:

    def __init__(self, root):

        self.root = root
        self.root.configure(bg=COLORS["background"])
        self.panneau = ttk.Frame(root)
        self.panneau.pack(fill="both", expand=True)

        self.root.title("MySQL Studio — Gestionnaire de bases de données")

        # Fenêtre principale grande, centrée sur l'écran
        largeur_ecran = root.winfo_screenwidth()
        hauteur_ecran = root.winfo_screenheight()
        largeur = min(1480, largeur_ecran - 40)
        hauteur = min(900, hauteur_ecran - 90)
        x = max((largeur_ecran - largeur) // 2, 0)
        y = max((hauteur_ecran - hauteur) // 2 - 20, 0)
        self.root.geometry(f"{largeur}x{hauteur}+{x}+{y}")
        self.root.minsize(1080, 700)

        # Disposition : bandeau noir (ligne 0), liseré bleu (ligne 1),
        # puis barre latérale + zone de contenu (ligne 2)

        self.panneau.rowconfigure(0, weight=0)
        self.panneau.rowconfigure(1, weight=0)
        self.panneau.rowconfigure(2, weight=1)
        self.panneau.columnconfigure(0, weight=0, minsize=270)
        self.panneau.columnconfigure(1, weight=1, minsize=680)

        # --- Bandeau supérieur noir ---
        self.header = ttk.Frame(self.panneau, style="Header.TFrame", padding=(38, 24))
        self.header.grid(row=0, column=0, columnspan=2, sticky="nsew")

        titre_box = ttk.Frame(self.header, style="Header.TFrame")
        titre_box.pack(side="left")
        ttk.Label(
            titre_box,
            text="MySQL Studio",
            style="HeaderTitle.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            titre_box,
            text="Créez, explorez et alimentez vos bases de données MySQL",
            style="HeaderSubtitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.header,
            text="●  Serveur MySQL · 127.0.0.1",
            style="HeaderBadge.TLabel"
        ).pack(side="right")

        # Liseré bleu sous le bandeau
        ttk.Frame(
            self.panneau, style="Accent.TFrame", height=4
        ).grid(row=1, column=0, columnspan=2, sticky="ew")

        # --- Barre latérale (noir bleuté) et zone de contenu (gris) ---
        self.spanneauG = ttk.Frame(self.panneau, style="Sidebar.TFrame", padding=(22, 30))
        self.spanneauD = ttk.Frame(self.panneau, style="TFrame", padding=42)

        self.spanneauG.grid(row=2, column=0, sticky="nsew")
        self.spanneauD.grid(row=2, column=1, sticky="nsew")

        # initialisation des variables
        self.db_connection = DBConnection()
        self.liste_tables = []
        self.index = -1

        # barre des menus
        menubar = tk.Menu(root)
        root.config(menu=menubar)

        # Options de style communes aux sous-menus
        menu_style = dict(
            tearoff=0,
            bg="#111827",
            fg="#F3F4F6",
            activebackground=COLORS["primary"],
            activeforeground="#FFFFFF",
            font=("Segoe UI", 10),
            borderwidth=0
        )

        # 2. Créer un sous-menu "Fichier"
        menu_fichier = tk.Menu(menubar, **menu_style)  # tearoff=0 supprime le pointillé de détachement

        menu_fichier.add_command(label="Nouvelle base de données",accelerator="Ctrl+N", command=self._creer_bd)
        menu_fichier.add_command(label="Ouvrir une base de données", accelerator="Ctrl+O", command=self._ouvrir_bd)
        menu_fichier.add_separator()  # ligne de séparation
        menu_fichier.add_command(label="Qutiter", accelerator="Ctrl+Q", command=root.quit)

        # 3. Créer un sous-menu "Édition"
        menu_action = tk.Menu(menubar, **menu_style)

        menu_action.add_command(label="Voir les bases de données", accelerator="Ctrl+D", command=self._ouvrir_bd)
        menu_action.add_command(label="Actualiser les bases de données", accelerator="Ctrl+A", command=self._load_databases)
        menu_action.add_command(label="Créer une base de données", accelerator="Ctrl+B", command=self._creer_bd)
        menu_action.add_command(label="Créer une table", accelerator="Ctrl+T", command=self._menu_creer_une_table)
       

        # 4. Créer un sous-menu "Aide" avec une sous-sous-menu (cascade)
        menu_aide = tk.Menu(menubar, **menu_style)

        menu_aide_raccourcis = tk.Menu(menu_aide, **menu_style)
        menu_aide_raccourcis.add_command(label="Ctrl+N → Nouvelle base de données", command=self._creer_bd)
        menu_aide_raccourcis.add_command(label="Ctrl+O → Ouvrir une base de données", command=self._ouvrir_bd)
        menu_aide_raccourcis.add_command(label="Ctrl+Q → Qutiter", command=root.quit)
        menu_aide_raccourcis.add_command(label="Ctrl+D → Voir les bases de données", command=self._load_databases)
        menu_aide_raccourcis.add_command(label="Ctrl+A → Actualiser les bases de données", command=self._load_databases)
        menu_aide_raccourcis.add_command(label="Ctrl+B → Créer une base de données", command=self._creer_bd)
        menu_aide_raccourcis.add_command(label="Ctrl+T → Créer une table", command=self._menu_creer_une_table)
        

        menu_aide.add_cascade(label="Raccourcis", menu=menu_aide_raccourcis)
        menu_aide.add_separator()
        menu_aide.add_command(label="À propos", command=lambda: messagebox.showinfo("À propos", "MySQLGenerator v. 1.2.4\nKim..."))

        # 5. Ajouter les sous-menus à la barre
        menubar.add_cascade(label="Fichier", menu=menu_fichier)
        menubar.add_cascade(label="Actions", menu=menu_action)
        menubar.add_cascade(label="Aide", menu=menu_aide)

        self._configurer_raccourcis()
       
        
        # --- Navigation (barre latérale) ---
        ttk.Label(
            self.spanneauG,
            text="ESPACE DE TRAVAIL",
            style="SidebarMuted.TLabel"
        ).pack(anchor="w", pady=(0, 12))

        self.btn_ouvrir_bd = ttk.Button(
            self.spanneauG,
            text="▸   Explorer les bases",
            command=self._ouvrir_bd,
            style="SidebarActive.TButton"
        )
        self.btn_ouvrir_bd.pack(fill="x", pady=5)

        self.btn_creer_bd = ttk.Button(
            self.spanneauG,
            text="＋   Créer une base",
            command=self._creer_bd,
            style="Sidebar.TButton"
        )
        self.btn_creer_bd.pack(fill="x", pady=5)

        # Pied de la barre latérale
        ttk.Label(
            self.spanneauG,
            text="MYSQL STUDIO  ·  VERSION 1.0",
            style="SidebarMuted.TLabel"
        ).pack(side="bottom", anchor="w")

        # --- Deux sous-conteneurs (cartes blanches) dans spanneauD ---
        self.frame_ouvrir = ttk.Frame(self.spanneauD, style="Card.TFrame", padding=42)
        self.frame_creer = ttk.Frame(self.spanneauD, style="Card.TFrame", padding=42)

        self._build_frame_ouvrir()
        self._build_frame_creer()

        # Afficher le panneau "ouvrir" par défaut
        self.frame_ouvrir.pack(fill="both", expand=True)

    def _configurer_raccourcis(self):
    
        raccourcis = {
            "<Control-n>": self._creer_bd,
            "<Control-o>": self._ouvrir_bd,
            "<Control-q>": self.root.quit,
            "<Control-d>": self._ouvrir_bd,
            "<Control-a>": self._load_databases,
            "<Control-b>": self._creer_bd,
            "<Control-t>": self._menu_creer_une_table,
        }

        for evenement, fonction in raccourcis.items():
            self.root.bind_all(
                evenement,
                lambda event, f=fonction: f()
            )

    def _build_frame_ouvrir(self):
        """Construit les widgets du panneau 'Ouvrir une BD'."""
        ttk.Label(
            self.frame_ouvrir,
            text="Ouvrir une base de données",
            style="CardTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_ouvrir,
            text="Connectez-vous au serveur, choisissez une base puis la table à afficher.",
            style="CardSubtitle.TLabel"
        ).pack(anchor="w", pady=(2, 18))

        ttk.Separator(self.frame_ouvrir).pack(fill="x", pady=(0, 22))

        ttk.Label(
            self.frame_ouvrir,
            text="1 · BASE DE DONNÉES",
            style="CardSection.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_ouvrir,
            text="Sélectionner ou créer une base de données",
            style="Card.TLabel"
        ).pack(anchor="w", pady=(8, 0))

        self.database_var = tk.StringVar()
        self.database_combo = ttk.Combobox(
            self.frame_ouvrir,
            textvariable=self.database_var,
            width=62
        )
        self.database_combo.pack(anchor="w", pady=(6, 14))

        boutons_bd = ttk.Frame(self.frame_ouvrir, style="Card.TFrame")
        boutons_bd.pack(anchor="w", pady=(0, 26))

        ttk.Button(
            boutons_bd,
            text="Actualiser les bases",
            command=self._load_databases
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            boutons_bd,
            text="Se connecter",
            command=self._show_tables,
            style="Primary.TButton"
        ).pack(side="left")

        ttk.Label(
            self.frame_ouvrir,
            text="2 · TABLE",
            style="CardSection.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_ouvrir,
            text="Sélectionner une table :",
            style="Card.TLabel"
        ).pack(anchor="w", pady=(8, 0))

        self.table_name = tk.StringVar()
        self.tables_combo = ttk.Combobox(
            self.frame_ouvrir,
            textvariable=self.table_name,
            width=62
        )
        self.tables_combo.pack(anchor="w", pady=(6, 14))

        btn_afficher = ttk.Button(
            self.frame_ouvrir,
            text="Afficher la table choisie",
            command=self._show_table_data,
            style="Primary.TButton"
        )
        btn_afficher.pack(anchor="w")

    def _build_frame_creer(self):
        """Construit les widgets du panneau 'Créer une BD'."""
        ttk.Label(
            self.frame_creer,
            text="Créer une base de données",
            style="CardTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_creer,
            text="Nommez votre base, définissez ses tables puis ajoutez vos premières données.",
            style="CardSubtitle.TLabel"
        ).pack(anchor="w", pady=(2, 18))

        ttk.Separator(self.frame_creer).pack(fill="x", pady=(0, 22))

        ttk.Label(
            self.frame_creer,
            text="1 · NOUVELLE BASE",
            style="CardSection.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_creer,
            text="Ou créer une nouvelle base",
            style="Card.TLabel"
        ).pack(anchor="w", pady=(8, 0))

        self.new_database = ttk.Entry(self.frame_creer, width=62)
        self.new_database.pack(anchor="w", pady=(6, 24))

        ttk.Label(
            self.frame_creer,
            text="2 · TABLES",
            style="CardSection.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.frame_creer,
            text="Et, créer de nouvelles tables",
            style="Card.TLabel"
        ).pack(anchor="w", pady=(8, 0))

        ttk.Button(
            self.frame_creer,
            text="Créer la Table",
            command=self._create_new_table,
            style="Primary.TButton"
        ).pack(anchor="w", pady=(6, 10))

        self.table_var = tk.StringVar()
        self.new_table_combo = ttk.Combobox(
            self.frame_creer,
            textvariable=self.table_var,
            width=62
        )
        self.new_table_combo.pack(anchor="w", pady=(0, 24))

        ttk.Label(
            self.frame_creer,
            text="3 · DONNÉES",
            style="CardSection.TLabel"
        ).pack(anchor="w")

        boutons_creer = ttk.Frame(self.frame_creer, style="Card.TFrame")
        boutons_creer.pack(anchor="w", pady=(8, 0))

        ttk.Button(
            boutons_creer,
            text="Insérer des valeurs",
            command=self._insert_new_values
        ).pack(side="left", padx=(0, 10))

        ttk.Button(
            boutons_creer,
            text="Afficher la nouvelle table",
            command=self._show_new_table,
            style="Primary.TButton"
        ).pack(side="left")

    def _ouvrir_bd(self):
        """Affiche le panneau 'Ouvrir' et masque celui de 'Créer'."""
        self.frame_creer.pack_forget()
        self.frame_ouvrir.pack(fill="both", expand=True)
        self.btn_ouvrir_bd.configure(style="SidebarActive.TButton")
        self.btn_creer_bd.configure(style="Sidebar.TButton")

    def _creer_bd(self):
        """Affiche le panneau 'Créer' et masque celui d' 'Ouvrir'."""
        self.frame_ouvrir.pack_forget()
        self.frame_creer.pack(fill="both", expand=True)
        self.btn_creer_bd.configure(style="SidebarActive.TButton")
        self.btn_ouvrir_bd.configure(style="Sidebar.TButton")

    def _load_databases(self):
       self._ouvrir_bd()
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
                parent=self.root
            )
            return
        if not nom_table:
            messagebox.showerror(
                "Erreur", "Choisissez une table !",
                parent=self.root
            )
            return
        parent = self.spanneauD.master
        self.table_ui = TableUI(parent, self.db_connection, nom_db, nom_table, True)



    def _create_new_table(self, menu=None):
        if menu is None:
            self.nom_db = self.new_database.get().strip()
        else:
            print("ds _create_new_table, self.nom_db : ", self.nom_db)

        if not self.nom_db :
            messagebox.showerror(
                "Erreur", "Choisissez une base de données !",
                parent=self.root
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
        parent = self.spanneauD.master
        liste_definitions_columns = self.db_connection.obtenir_donnees(self.nom_db, "app_columns")
        form_insertion_data = FormTableUI(parent, self.root, self.db_connection, self.nom_db, self.table_name, liste_definitions_columns)

    def _show_new_table(self):

        self.nom_db = self.new_database.get().strip()
        self.table_name = self.new_table_combo.get()
        print("ds _create_new_table, self.nom_db : ", self.nom_db)
        if not self.nom_db :
            messagebox.showerror(
                "Erreur", "Choisissez une base de données !",
                parent=self.root
            )
            return
        data = self.db_connection.obtenir_donnees(self.nom_db, self.table_name)
        parent = self.spanneauD.master
        if data :
            table_data_exist = True
        else :
            table_data_exist = False
        self.table_ui = TableUI(parent, self.db_connection, self.nom_db, self.table_name, table_data_exist )

    def _menu_creer_une_table(self):
        self._creer_bd()
        
        valeur = simpledialog.askstring(
            "Nouvelle base de données à créer ",
            "Veuillez saisir le nom de la nouvelle\n base de données à créer :"
        )

        self.nom_db = valeur
        self.new_database.insert(0, self.nom_db)
        self. _create_new_table(menu="menu")
        
        

if __name__ == "__main__":
    from widgets.theme import apply_theme
    fenetre = tk.Tk()
    apply_theme(fenetre)
    app = UI(fenetre)
    fenetre.mainloop()
