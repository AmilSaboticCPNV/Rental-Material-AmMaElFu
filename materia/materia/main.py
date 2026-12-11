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
    def __init__(s):
        super().__init__()
        s.title("MATÉRIA — Gestion du matériel");
        s.geometry("1360x900"); s.minsize(1100, 700)
        s.configure(fg_color=BG)
        s.grid_columnconfigure(1, weight=1); s.grid_rowconfigure(1, weight=1)

        side = ctk.CTkFrame(s, fg_color=SIDE, width=220, corner_radius=0)
        side.grid(row=0, column=0, rowspan=2, sticky="ns"); side.grid_propagate(False)

        lbl(side, "MATÉRIA", 18, "bold", "white").pack(anchor="w", padx=22, pady=(22, 0))
        lbl(side, "CPNV · JIE 2026", 9, "bold", "#bacfe5").pack(anchor="w", padx=22, pady=(2, 40))
        s.nav = {}

        for k, ic, t, _ in NAV:
            b = ctk.CTkButton(side, text=f"{ic}    {t}", anchor="w", height=38, corner_radius=7, fg_color="transparent",
                              hover_color=ACT, text_color="#b8c9de", font=ctk.CTkFont(size=12), command=lambda k=k: s.show(k))
            b.pack(fill="x", padx=10, pady=5); s.nav[k] = b

        lbl(side, "Version locale · SQLite", 9, c="#adc2d6").pack(side="bottom", anchor="w", padx=22, pady=20)

        top = ctk.CTkFrame(s, fg_color="white", height=62, corner_radius=0, border_width=1, border_color=BORDER)
        top.grid(row=0, column=1, sticky="ew"); top.pack_propagate(False)

        lbl(top, "Application de gestion des prêts de matériel", 12, "bold").pack(side="left", padx=28)
        ctk.CTkLabel(top, text="JD", width=34, height=34, corner_radius=17, fg_color="#e5f0fc", text_color=PRIMARY,
                     font=ctk.CTkFont(size=10, weight="bold")).pack(side="right", padx=26)

        s.body = ctk.CTkFrame(s, fg_color=BG, corner_radius=0)
        s.body.grid(row=1, column=1, sticky="nsew")
        s.pages = {k: cls(s) for k, _, _, cls in NAV}
        s.cur = None
        s.show("dash")

    def show(s, key):
        if s.cur: s.pages[s.cur].pack_forget()
        s.cur = key

        for k, b in s.nav.items():
            b.configure(fg_color=ACT if k == key else "transparent", text_color="white" if k == key else "#b8c9de")

        s.pages[key].refresh()
        s.pages[key].pack(fill="both", expand=True)


if __name__ == "__main__":
    ctk.set_appearance_mode("light")
    App().mainloop()
