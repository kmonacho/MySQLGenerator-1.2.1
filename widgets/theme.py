import tkinter as tk
from tkinter import ttk


# Palette : noir, bleu, gris
COLORS = {
    "background": "#E5E7EB",      # gris clair (fond des fenêtres)
    "surface": "#FFFFFF",         # cartes blanches
    "sidebar": "#0B1220",         # noir bleuté (barre latérale)
    "header": "#05070B",          # noir (bandeaux d'en-tête / pieds de page)
    "primary": "#2563EB",         # bleu principal
    "primary_hover": "#1D4ED8",
    "secondary": "#0369A1",       # bleu profond
    "text": "#111827",
    "muted": "#6B7280",
    "border": "#D1D5DB",
    "success": "#16A34A",
    "danger": "#DC2626",
    "selection": "#BFDBFE",
    "gray_button": "#374151",     # boutons gris foncé (bien visibles)
    "gray_hover": "#4B5563",
    "row_alt": "#F3F4F6",
    "sidebar_item": "#151F33",
    "sidebar_hover": "#1F2E4A",
}


def apply_theme(root):

    style = ttk.Style(root)

    # Thème de base
    style.theme_use("clam")

    # --------------------------------
    # Configuration générale
    # --------------------------------

    root.configure(bg=COLORS["background"])

    # Listes déroulantes des Combobox (widget Tk natif)
    root.option_add("*TCombobox*Listbox.background", "#FFFFFF")
    root.option_add("*TCombobox*Listbox.foreground", COLORS["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", COLORS["primary"])
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
    root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

    # --------------------------------
    # Frames
    # --------------------------------

    style.configure(
        "TFrame",
        background=COLORS["background"]
    )

    style.configure(
        "Card.TFrame",
        background=COLORS["surface"],
        relief="flat"
    )

    style.configure(
        "Sidebar.TFrame",
        background=COLORS["sidebar"]
    )

    style.configure(
        "Header.TFrame",
        background=COLORS["header"]
    )

    style.configure(
        "Accent.TFrame",
        background=COLORS["primary"]
    )

    # --------------------------------
    # Labels
    # --------------------------------

    style.configure(
        "TLabel",
        background=COLORS["background"],
        foreground=COLORS["text"],
        font=("Segoe UI", 10)
    )

    style.configure(
        "Title.TLabel",
        font=("Segoe UI", 22, "bold"),
        foreground=COLORS["text"]
    )

    style.configure(
        "Subtitle.TLabel",
        font=("Segoe UI", 10),
        foreground=COLORS["muted"]
    )

    style.configure(
        "Card.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        font=("Segoe UI", 10)
    )

    style.configure(
        "CardTitle.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        font=("Segoe UI", 18, "bold")
    )

    style.configure(
        "CardSubtitle.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["muted"],
        font=("Segoe UI", 10)
    )

    style.configure(
        "CardSection.TLabel",
        background=COLORS["surface"],
        foreground=COLORS["primary"],
        font=("Segoe UI", 9, "bold")
    )

    style.configure(
        "Header.TLabel",
        background=COLORS["header"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10)
    )

    style.configure(
        "HeaderTitle.TLabel",
        background=COLORS["header"],
        foreground="#FFFFFF",
        font=("Segoe UI", 20, "bold")
    )

    style.configure(
        "HeaderSubtitle.TLabel",
        background=COLORS["header"],
        foreground="#9CA3AF",
        font=("Segoe UI", 10)
    )

    style.configure(
        "HeaderBadge.TLabel",
        background=COLORS["header"],
        foreground="#60A5FA",
        font=("Segoe UI", 10, "bold")
    )

    style.configure(
        "Sidebar.TLabel",
        background=COLORS["sidebar"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10)
    )

    style.configure(
        "SidebarMuted.TLabel",
        background=COLORS["sidebar"],
        foreground="#6B7280",
        font=("Segoe UI", 9, "bold")
    )

    style.configure(
        "SidebarTitle.TLabel",
        background=COLORS["sidebar"],
        foreground="#FFFFFF",
        font=("Segoe UI", 20, "bold")
    )

    # --------------------------------
    # Boutons
    # --------------------------------
    # Bouton par défaut : gris foncé, texte blanc → très visible
    # sur les fonds gris clair et sur les cartes blanches.

    style.configure(
        "TButton",
        font=("Segoe UI", 10, "bold"),
        padding=(16, 10),
        background=COLORS["gray_button"],
        foreground="#FFFFFF",
        borderwidth=1,
        bordercolor=COLORS["gray_button"],
        lightcolor=COLORS["gray_button"],
        darkcolor=COLORS["gray_button"],
        focuscolor=COLORS["gray_button"]
    )

    style.map(
        "TButton",
        background=[
            ("active", COLORS["gray_hover"]),
            ("pressed", "#1F2937")
        ],
        bordercolor=[
            ("active", COLORS["gray_hover"]),
            ("pressed", "#1F2937")
        ],
        lightcolor=[
            ("active", COLORS["gray_hover"]),
            ("pressed", "#1F2937")
        ],
        darkcolor=[
            ("active", COLORS["gray_hover"]),
            ("pressed", "#1F2937")
        ],
        foreground=[
            ("disabled", "#9CA3AF"),
            ("!disabled", "#FFFFFF")
        ]
    )

    style.configure(
        "Primary.TButton",
        background=COLORS["primary"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padding=(18, 11),
        bordercolor=COLORS["primary"],
        lightcolor=COLORS["primary"],
        darkcolor=COLORS["primary"],
        focuscolor=COLORS["primary"]
    )

    style.map(
        "Primary.TButton",
        background=[
            ("active", COLORS["primary_hover"]),
            ("pressed", "#1E3A8A")
        ],
        bordercolor=[
            ("active", COLORS["primary_hover"]),
            ("pressed", "#1E3A8A")
        ],
        lightcolor=[
            ("active", COLORS["primary_hover"]),
            ("pressed", "#1E3A8A")
        ],
        darkcolor=[
            ("active", COLORS["primary_hover"]),
            ("pressed", "#1E3A8A")
        ],
        foreground=[
            ("disabled", "#CBD5E1"),
            ("!disabled", "#FFFFFF")
        ]
    )

    style.configure(
        "Success.TButton",
        background=COLORS["secondary"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padding=(16, 10),
        bordercolor=COLORS["secondary"],
        lightcolor=COLORS["secondary"],
        darkcolor=COLORS["secondary"],
        focuscolor=COLORS["secondary"]
    )

    style.map(
        "Success.TButton",
        background=[
            ("active", "#075985")
        ],
        bordercolor=[
            ("active", "#075985")
        ],
        lightcolor=[
            ("active", "#075985")
        ],
        darkcolor=[
            ("active", "#075985")
        ]
    )

    style.configure(
        "Danger.TButton",
        background=COLORS["danger"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padding=(16, 10),
        bordercolor=COLORS["danger"],
        lightcolor=COLORS["danger"],
        darkcolor=COLORS["danger"],
        focuscolor=COLORS["danger"]
    )

    style.map(
        "Danger.TButton",
        background=[
            ("active", "#B91C1C")
        ],
        bordercolor=[
            ("active", "#B91C1C")
        ],
        lightcolor=[
            ("active", "#B91C1C")
        ],
        darkcolor=[
            ("active", "#B91C1C")
        ]
    )

    # Boutons de navigation de la barre latérale

    style.configure(
        "Sidebar.TButton",
        background=COLORS["sidebar_item"],
        foreground="#E5E7EB",
        font=("Segoe UI", 11),
        padding=(18, 14),
        anchor="w",
        borderwidth=0,
        bordercolor=COLORS["sidebar_item"],
        lightcolor=COLORS["sidebar_item"],
        darkcolor=COLORS["sidebar_item"],
        focuscolor=COLORS["sidebar_item"]
    )

    style.map(
        "Sidebar.TButton",
        background=[
            ("active", COLORS["sidebar_hover"])
        ],
        bordercolor=[
            ("active", COLORS["sidebar_hover"])
        ],
        lightcolor=[
            ("active", COLORS["sidebar_hover"])
        ],
        darkcolor=[
            ("active", COLORS["sidebar_hover"])
        ]
    )

    style.configure(
        "SidebarActive.TButton",
        background=COLORS["primary"],
        foreground="#FFFFFF",
        font=("Segoe UI", 11, "bold"),
        padding=(18, 14),
        anchor="w",
        borderwidth=0,
        bordercolor=COLORS["primary"],
        lightcolor=COLORS["primary"],
        darkcolor=COLORS["primary"],
        focuscolor=COLORS["primary"]
    )

    style.map(
        "SidebarActive.TButton",
        background=[
            ("active", COLORS["primary_hover"])
        ],
        bordercolor=[
            ("active", COLORS["primary_hover"])
        ],
        lightcolor=[
            ("active", COLORS["primary_hover"])
        ],
        darkcolor=[
            ("active", COLORS["primary_hover"])
        ]
    )

    # --------------------------------
    # Entrées
    # --------------------------------

    style.configure(
        "TEntry",
        padding=9,
        font=("Segoe UI", 10),
        fieldbackground="#FFFFFF",
        foreground=COLORS["text"],
        bordercolor="#9CA3AF",
        lightcolor="#9CA3AF",
        darkcolor="#9CA3AF"
    )

    style.map(
        "TEntry",
        bordercolor=[
            ("focus", COLORS["primary"])
        ],
        lightcolor=[
            ("focus", COLORS["primary"])
        ],
        darkcolor=[
            ("focus", COLORS["primary"])
        ],
        fieldbackground=[
            ("readonly", COLORS["row_alt"])
        ]
    )

    # --------------------------------
    # Combobox
    # --------------------------------

    style.configure(
        "TCombobox",
        padding=9,
        font=("Segoe UI", 10),
        fieldbackground="#FFFFFF",
        background="#FFFFFF",
        foreground=COLORS["text"],
        arrowcolor=COLORS["gray_button"],
        bordercolor="#9CA3AF",
        lightcolor="#9CA3AF",
        darkcolor="#9CA3AF"
    )

    style.map(
        "TCombobox",
        fieldbackground=[
            ("readonly", "#FFFFFF")
        ],
        selectbackground=[
            ("readonly", "#FFFFFF")
        ],
        selectforeground=[
            ("readonly", COLORS["text"])
        ],
        bordercolor=[
            ("focus", COLORS["primary"])
        ],
        lightcolor=[
            ("focus", COLORS["primary"])
        ],
        darkcolor=[
            ("focus", COLORS["primary"])
        ]
    )

    # --------------------------------
    # Treeview
    # --------------------------------

    style.configure(
        "Treeview",
        background="#FFFFFF",
        foreground=COLORS["text"],
        fieldbackground="#FFFFFF",
        font=("Segoe UI", 10),
        rowheight=36,
        borderwidth=0
    )

    style.configure(
        "Treeview.Heading",
        background="#111827",
        foreground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padding=11,
        relief="flat"
    )

    style.map(
        "Treeview",
        background=[
            ("selected", COLORS["primary"])
        ],
        foreground=[
            ("selected", "#FFFFFF")
        ]
    )

    style.map(
        "Treeview.Heading",
        background=[
            ("active", "#1F2937")
        ]
    )

    # --------------------------------
    # Scrollbars
    # --------------------------------

    style.configure(
        "Vertical.TScrollbar",
        background="#9CA3AF",
        troughcolor="#E5E7EB",
        bordercolor="#E5E7EB",
        borderwidth=0,
        arrowsize=14
    )

    style.configure(
        "Horizontal.TScrollbar",
        background="#9CA3AF",
        troughcolor="#E5E7EB",
        bordercolor="#E5E7EB",
        borderwidth=0,
        arrowsize=14
    )

    style.map(
        "Vertical.TScrollbar",
        background=[("active", COLORS["primary"])]
    )

    style.map(
        "Horizontal.TScrollbar",
        background=[("active", COLORS["primary"])]
    )

    # --------------------------------
    # Séparateurs
    # --------------------------------

    style.configure(
        "TSeparator",
        background=COLORS["border"]
    )

    # --------------------------------
    # Checkbuttons
    # --------------------------------

    style.configure(
        "TCheckbutton",
        background=COLORS["background"],
        foreground=COLORS["text"],
        font=("Segoe UI", 10)
    )

    style.configure(
        "Card.TCheckbutton",
        background=COLORS["surface"],
        foreground=COLORS["text"],
        font=("Segoe UI", 10)
    )

    style.map(
        "TCheckbutton",
        indicatorcolor=[("selected", COLORS["primary"])]
    )

    style.map(
        "Card.TCheckbutton",
        background=[("active", COLORS["surface"])],
        indicatorcolor=[("selected", COLORS["primary"])]
    )

    return style


def style_window(window, title, geometry=None):

    window.title(title)
    window.configure(bg=COLORS["background"])

    if geometry:
        window.geometry(geometry)

    window.minsize(650, 400)
