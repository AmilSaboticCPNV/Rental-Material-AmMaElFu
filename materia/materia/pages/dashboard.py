"""01 · Tableau de bord"""
import customtkinter as ctk
from core.db import q, LOANS_SQL, inventory, availability, d
from core.ui import *


# ===================== BACKEND =====================
def stats():
    st = [availability(r) for r in inventory()]
    return {"Équipements": len(st), "Disponibles": st.count("Disponible"),
            "Empruntés": st.count("Emprunté"), "Indisponibles": st.count("Indisponible")}


def active_loans():
    return q(LOANS_SQL + "WHERE l.status='En cours' ORDER BY l.start")


# ===================== FRONTEND =====================
class Dashboard(Page):
    ttl, sub = "Tableau de bord", "Vue d'ensemble du matériel, des prêts en cours et des alertes."
    act = ("＋ Nouveau prêt", lambda s: s.app.show("loans"))

    def build(s):
        row = ctk.CTkFrame(s.main, fg_color="transparent")
        row.pack(fill="x", pady=(0, 16))
        s.stats = {}
        for i, (k, c) in enumerate([("Équipements", PRIMARY), ("Disponibles", GREEN), ("Empruntés", ORANGE), ("Indisponibles", RED)]):
            row.grid_columnconfigure(i, weight=1, uniform="s")
            cd = card(row)
            cd.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0 if i == 3 else 8))
            lbl(cd, k, 10, "medium", MUTED).pack(anchor="w", padx=16, pady=(14, 0))
            s.stats[k] = lbl(cd, "0", 26, "bold", c)
            s.stats[k].pack(anchor="w", padx=16, pady=(2, 14))
        low = ctk.CTkFrame(s.main, fg_color="transparent")
        low.pack(fill="x")
        low.grid_columnconfigure(0, weight=2)
        low.grid_columnconfigure(1, weight=1)
        left = card(low)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        lbl(left, "Prêts en cours", 15, "bold").pack(anchor="w", padx=22, pady=(18, 10))
        s.t = Table(left, ["Équipement", "Emprunteur", "Départ", "Retour prévu"], [3, 3, 2, 2])
        s.t.pack(fill="x", padx=22)
        lbl(left, "Raccourcis", 12, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        sc = ctk.CTkFrame(left, fg_color="transparent")
        sc.pack(anchor="w", padx=22, pady=(0, 20))
        for t, k in [("Gérer le catalogue", "cats"), ("Inscrire emprunteur", "borrow"), ("Voir l'historique", "hist")]:
            btn(sc, t, lambda k=k: s.app.show(k), primary=False).pack(side="left", padx=(0, 12))
        right = card(low)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        lbl(right, "Règles métier", 15, "bold").pack(anchor="w", padx=22, pady=(18, 10))
        for t in ["Un seul prêt actif par équipement", "Hors service : prêt interdit",
                  "Retour enregistré une seule fois", "Historique conservé"]:
            r = ctk.CTkFrame(right, fg_color="transparent")
            r.pack(fill="x", padx=22, pady=10)
            lbl(r, "✓", 14, "bold", GREEN).pack(side="left", padx=(0, 10))
            lbl(r, t, 11).pack(side="left")
        ctk.CTkLabel(right, text="  Fonctionnement hors ligne  ", fg_color="#e3f5e8", text_color=GREEN, corner_radius=12,
                     font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=22, pady=(20, 22))

    def refresh(s):
        for k, v in stats().items(): s.stats[k].configure(text=str(v))
        s.t.set([[l["ename"], l["bname"], d(l["start"]), d(l["due"])] for l in active_loans()])
