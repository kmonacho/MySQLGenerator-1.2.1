import tkinter as tk

from widgets.UI import UI
from widgets.theme import apply_theme


if __name__ == "__main__":
    fenetre = tk.Tk()
    apply_theme(fenetre)
    app = UI(fenetre)
    fenetre.mainloop()
