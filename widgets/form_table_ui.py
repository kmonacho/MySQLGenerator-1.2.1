import tkinter as tk
from tkinter import ttk, messagebox
import re
from tkcalendar import DateEntry
from datetime import date
from widgets.column_dialog import ColumnDialog



class FormTableUI(tk.Toplevel):

    def __init__(self, parent, root, db_connection, database_name, table_name, liste_definitions_columns):
        super().__init__(parent)
        self.root = root
        columns_name, data_types, columns_types = db_connection.get_columns_types(database_name, table_name)
        window = ttk.Frame(parent)
        frame = ttk.Frame(window, height=35)
        frame.pack(fill="x", side="top", padx=10, pady=10)
        liste_Entry = []
        entete = ttk.Frame(frame)
        for i, column_name in enumerate(columns_name):
            liste_Entry.append(ttk.Entry(entete, textvariable=columns_name, width=120))
            liste_Entry[i].pack(side="left")

        entete.pack(side="top", fill="x", expand=True)

        liste_widgets = []
        liste_StringVars = []
        liste_BooleanVars = []
        liste_Frames = []
        liste_Checkbutton = []
        liste_Entries = []
        liste_StringVars2 = []
        ligne = ttk.Frame(frame)
        for i, data_type in enumerate(data_types):
            if data_type == "ENUM":
                liste_StringVars.append(tk.StringVar())
                liste_widgets.append(ttk.Combobox(ligne, textvariable=liste_StringVars[i], width=120))
                liste_widgets[i]["values"]= self._extraire_enum(columns_types[i])
                liste_widgets[i].pack(side="left", fill="both", expand=True)
            elif data_type == "TINYINT" or data_type == "BOOLEAN":
                liste_BooleanVars.append(tk.BooleanVar(False))
                liste_Frames.append(ttk.Frame(ligne, width=120))
                liste_Checkbutton.append(ttk.Checkbutton(liste_Frames[i], variable=liste_BooleanVars[i]))
                
                liste_Checkbutton[i].pack(side="center", pady = 3)
                liste_widgets.append(liste_Frames[i])
                liste_widgets[i].pack(side="left",fill="both", expand=True)
            else :
                liste_StringVars2.append(tk.StringVar())
                liste_Entries.append(ttk.Entry(ligne, textvariable=liste_StringVars2[i], width=120))
                liste_Entries[i].pack(side="left", fill="both", expand=True)

        ligne.pack(side="top", fill="x", expand=True)


        vsb = ttk.Scrollbar(
            frame,
            orient="vertical",
            command=frame.yview
        )

        self.window.configure(
            yscrollcommand=vsb.set
        )

        # --------------------------------
        # Scrollbar horizontale
        # --------------------------------

        hsb = ttk.Scrollbar(
            frame,
            orient="horizontal",
            command=frame.xview
        )

        self.window.configure(
            xscrollcommand=hsb.set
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

        window.grid_rowconfigure(0, weight=1)
        window.grid_columnconfigure(0, weight=1)

        # --------------------------------
        # Configuration des colonnes
        # --------------------------------
        

  

    def _extraire_enum(self, chaine):
        m = re.search(r'enum\s*\(([^)]*)\)', chaine, re.IGNORECASE)
        if not m:
            return []
        return [v.strip().strip("'\"") for v in m.group(1).split(",")]
   
    
    def _enregistrer(self):
            pass