import tkinter as tk
from tkinter import ttk

# Palette MySQL Studio — interface claire, contrastée et cohérente.
COLORS = {
    "background": "#F3F6FB",
    "surface": "#FFFFFF",
    "sidebar": "#17243A",
    "sidebar_item": "#243650",
    "sidebar_hover": "#304765",
    "header": "#142238",
    "primary": "#356AE6",
    "primary_hover": "#2858C7",
    "secondary": "#0F9D8A",
    "text": "#1C2B3A",
    "muted": "#718096",
    "border": "#E3EAF2",
    "success": "#15966B",
    "danger": "#D94B5B",
    "selection": "#DCE8FF",
    "gray_button": "#52647A",
    "gray_hover": "#3F5065",
    "row_alt": "#F5F8FC",
}

def apply_theme(root):
    style = ttk.Style(root)
    style.theme_use("clam")
    root.configure(bg=COLORS["background"])
    root.option_add("*Font", ("Segoe UI", 10))
    root.option_add("*TCombobox*Listbox.background", COLORS["surface"])
    root.option_add("*TCombobox*Listbox.foreground", COLORS["text"])
    root.option_add("*TCombobox*Listbox.selectBackground", COLORS["primary"])
    root.option_add("*TCombobox*Listbox.selectForeground", "#FFFFFF")
    root.option_add("*TCombobox*Listbox.font", ("Segoe UI", 10))

    style.configure("TFrame", background=COLORS["background"])
    style.configure("Card.TFrame", background=COLORS["surface"], relief="flat", borderwidth=0)
    style.configure("Sidebar.TFrame", background=COLORS["sidebar"])
    style.configure("Header.TFrame", background=COLORS["header"])
    style.configure("Accent.TFrame", background=COLORS["primary"])

    style.configure("TLabel", background=COLORS["background"], foreground=COLORS["text"], font=("Segoe UI", 10))
    style.configure("Card.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=("Segoe UI", 10))
    style.configure("CardTitle.TLabel", background=COLORS["surface"], foreground=COLORS["text"], font=("Segoe UI Semibold", 22))
    style.configure("CardSubtitle.TLabel", background=COLORS["surface"], foreground=COLORS["muted"], font=("Segoe UI", 10))
    style.configure("CardSection.TLabel", background=COLORS["surface"], foreground=COLORS["primary"], font=("Segoe UI Semibold", 9))
    style.configure("HeaderTitle.TLabel", background=COLORS["header"], foreground="#FFFFFF", font=("Segoe UI Semibold", 23))
    style.configure("HeaderSubtitle.TLabel", background=COLORS["header"], foreground="#B8C6D9", font=("Segoe UI", 10))
    style.configure("HeaderBadge.TLabel", background="#243650", foreground="#DCE8F8", font=("Segoe UI Semibold", 9), padding=(13, 8))
    style.configure("SidebarMuted.TLabel", background=COLORS["sidebar"], foreground="#91A2B9", font=("Segoe UI Semibold", 9))
    style.configure("Sidebar.TLabel", background=COLORS["sidebar"], foreground="#D8E2EF")

    for name, bg, fg, active in [
        ("TButton", "#E8EEF6", COLORS["text"], "#DCE5F0"),
        ("Primary.TButton", COLORS["primary"], "#FFFFFF", COLORS["primary_hover"]),
        ("Success.TButton", COLORS["success"], "#FFFFFF", "#117B5A"),
        ("Danger.TButton", COLORS["danger"], "#FFFFFF", "#BE3949"),
        ("Sidebar.TButton", COLORS["sidebar"], "#D8E2EF", COLORS["sidebar_hover"]),
        ("SidebarActive.TButton", COLORS["sidebar_item"], "#FFFFFF", COLORS["sidebar_hover"]),
    ]:
        style.configure(name, background=bg, foreground=fg, font=("Segoe UI Semibold", 10),
                        padding=(15, 10), borderwidth=0, focusthickness=0, relief="flat")
        style.map(name, background=[("disabled", "#E8EDF3"), ("pressed", active), ("active", active)],
                  foreground=[("disabled", "#AAB5C3"), ("!disabled", fg)])

    style.configure("TEntry", fieldbackground="#FFFFFF", foreground=COLORS["text"],
                    insertcolor=COLORS["primary"], padding=(11, 9), borderwidth=1,
                    relief="flat")
    style.map("TEntry", bordercolor=[("focus", COLORS["primary"]), ("!focus", COLORS["border"])],
              lightcolor=[("focus", COLORS["primary"]), ("!focus", COLORS["border"])],
              darkcolor=[("focus", COLORS["primary"]), ("!focus", COLORS["border"])])

    style.configure("TCombobox", fieldbackground="#FFFFFF", background="#FFFFFF",
                    foreground=COLORS["text"], arrowcolor=COLORS["muted"],
                    padding=(10, 8), borderwidth=1, relief="flat")
    style.map("TCombobox", fieldbackground=[("readonly", "#FFFFFF"), ("disabled", "#F0F3F8")],
              selectbackground=[("readonly", "#FFFFFF")], selectforeground=[("readonly", COLORS["text"])],
              bordercolor=[("focus", COLORS["primary"]), ("!focus", COLORS["border"])])

    style.configure("Treeview", background="#FFFFFF", fieldbackground="#FFFFFF",
                    foreground=COLORS["text"], font=("Segoe UI", 10), rowheight=36,
                    borderwidth=0, relief="flat")
    style.configure("Treeview.Heading", background="#EAF0F7", foreground="#34465C",
                    font=("Segoe UI Semibold", 9), padding=(12, 12), relief="flat", borderwidth=0)
    style.map("Treeview", background=[("selected", COLORS["selection"])],
              foreground=[("selected", COLORS["text"])])
    style.map("Treeview.Heading", background=[("active", "#DDE7F3")])

    style.configure("TScrollbar", background="#C7D2E0", troughcolor=COLORS["background"],
                    borderwidth=0, arrowsize=13)
    style.map("TScrollbar", background=[("active", COLORS["primary"])])
    style.configure("TSeparator", background=COLORS["border"])
    style.configure("TCheckbutton", background=COLORS["background"], foreground=COLORS["text"],
                    font=("Segoe UI", 10), padding=5)
    style.configure("Card.TCheckbutton", background=COLORS["surface"], foreground=COLORS["text"],
                    font=("Segoe UI", 10), padding=5)
    style.map("TCheckbutton", background=[("active", COLORS["background"])],
              indicatorcolor=[("selected", COLORS["primary"])])
    style.map("Card.TCheckbutton", background=[("active", COLORS["surface"])],
              indicatorcolor=[("selected", COLORS["primary"])])
    return style

def style_window(window, title, geometry=None):
    window.title(title)
    window.configure(bg=COLORS["background"])
    if geometry:
        window.geometry(geometry)
    window.minsize(760, 520)
