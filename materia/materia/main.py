"""MATÉRIA — point d'entrée.   pip install customtkinter   puis   python main.py"""
import customtkinter as ctk
from core.ui import *
from pages.dashboard import Dashboard
from pages.categories import Categories
from pages.equipments import Equipments
from pages.borrowers import Borrowers
from pages.loans import Loans
from pages.history import History


NAV = [("dash", "⌂", "Tableau de bord", Dashboard), ("cats", "▣", "Catégories", Categories),
       ("equip", "▤", "Équipements", Equipments), ("borrow", "♙", "Emprunteurs", Borrowers),
       ("loans", "↗", "Prêts / Retours", Loans), ("hist", "◷", "Historique", History)]


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MATÉRIA — Gestion du matériel")
        self.geometry("1360x900"); self.minsize(1100, 700)
        self.configure(fg_color=BG)
        self.grid_columnconfigure(1, weight=1); self.grid_rowconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(self, fg_color=SIDE, width=220, corner_radius=0)
        sidebar.grid(row=0, column=0, rowspan=2, sticky="ns"); sidebar.grid_propagate(False)

        lbl(sidebar, "MATÉRIA", 18, "bold", "white").pack(anchor="w", padx=22, pady=(22, 0))
        lbl(sidebar, "CPNV · JIE 2026", 9, "bold", "#bacfe5").pack(anchor="w", padx=22, pady=(2, 40))
        self.nav = {}

        for page_key, icon, page_title, _page_class in NAV:
            nav_button = ctk.CTkButton(sidebar, text=f"{icon}    {page_title}", anchor="w", height=38, corner_radius=7,
                                       fg_color="transparent", hover_color=ACT, text_color="#b8c9de",
                                       font=ctk.CTkFont(size=12), command=lambda page_key=page_key: self.show(page_key))
            nav_button.pack(fill="x", padx=10, pady=5)
            self.nav[page_key] = nav_button

        lbl(sidebar, "Version locale · SQLite", 9, c="#adc2d6").pack(side="bottom", anchor="w", padx=22, pady=20)

        top_bar = ctk.CTkFrame(self, fg_color="white", height=62, corner_radius=0, border_width=1, border_color=BORDER)
        top_bar.grid(row=0, column=1, sticky="ew"); top_bar.pack_propagate(False)

        lbl(top_bar, "Application de gestion des prêts de matériel", 12, "bold").pack(side="left", padx=28)
        ctk.CTkLabel(top_bar, text="JD", width=34, height=34, corner_radius=17, fg_color="#e5f0fc", text_color=PRIMARY,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(side="right", padx=26)

        self.body = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.body.grid(row=1, column=1, sticky="nsew")
        self.pages = {page_key: page_class(self) for page_key, _, _, page_class in NAV}
        self.current_key = None
        self.show("dash")

    def show(self, key):
        if self.current_key: self.pages[self.current_key].pack_forget()
        self.current_key = key

        for nav_key, nav_button in self.nav.items():
            nav_button.configure(fg_color=ACT if nav_key == key else "transparent",
                                 text_color="white" if nav_key == key else "#b8c9de")

        self.pages[key].refresh()
        self.pages[key].pack(fill="both", expand=True)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    App().mainloop()