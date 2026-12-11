"""01 · Tableau de bord"""
import customtkinter as ctk
from core.db import q as run_query, LOANS_SQL, inventory, availability, d as format_date
from core.ui import *


# ===================== BACKEND =====================
def stats():
    statuses = [availability(equipment) for equipment in inventory()]
    return {"Équipements": len(statuses), "Disponibles": statuses.count("Disponible"),
            "Empruntés": statuses.count("Emprunté"), "Indisponibles": statuses.count("Indisponible")}


def active_loans():
    return run_query(LOANS_SQL + "WHERE l.status='En cours' ORDER BY l.start")


# ===================== FRONTEND =====================
class Dashboard(Page):
    ttl, sub = "Tableau de bord", "Vue d'ensemble du matériel, des prêts en cours et des alertes."
    act = ("＋ Nouveau prêt", lambda page: page.app.show("loans"))

    def build(self):
        stats_row = ctk.CTkFrame(self.main, fg_color="transparent")
        stats_row.pack(fill="x", pady=(0, 16))
        self.stats = {}
        for index, (label, color) in enumerate([("Équipements", PRIMARY), ("Disponibles", GREEN),
                                                ("Empruntés", ORANGE), ("Indisponibles", RED)]):
            stats_row.grid_columnconfigure(index, weight=1, uniform="s")
            stat_card = card(stats_row)
            stat_card.grid(row=0, column=index, sticky="ew", padx=(0 if index == 0 else 8, 0 if index == 3 else 8))
            lbl(stat_card, label, 10, "medium", MUTED).pack(anchor="w", padx=16, pady=(14, 0))
            self.stats[label] = lbl(stat_card, "0", 26, "bold", color)
            self.stats[label].pack(anchor="w", padx=16, pady=(2, 14))

        lower_row = ctk.CTkFrame(self.main, fg_color="transparent")
        lower_row.pack(fill="x")
        lower_row.grid_columnconfigure(0, weight=2)
        lower_row.grid_columnconfigure(1, weight=1)

        left_card = card(lower_row)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        lbl(left_card, "Prêts en cours", 15, "bold").pack(anchor="w", padx=22, pady=(18, 10))
        self.table = Table(left_card, ["Équipement", "Emprunteur", "Départ", "Retour prévu"], [3, 3, 2, 2])
        self.table.pack(fill="x", padx=22)
        lbl(left_card, "Raccourcis", 12, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        shortcuts_frame = ctk.CTkFrame(left_card, fg_color="transparent")
        shortcuts_frame.pack(anchor="w", padx=22, pady=(0, 20))
        for text, page_key in [("Gérer le catalogue", "cats"), ("Inscrire emprunteur", "borrow"),
                               ("Voir l'historique", "hist")]:
            btn(shortcuts_frame, text, lambda page_key=page_key: self.app.show(page_key), primary=False).pack(side="left", padx=(0, 12))

        right_card = card(lower_row)
        right_card.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        lbl(right_card, "Règles métier", 15, "bold").pack(anchor="w", padx=22, pady=(18, 10))
        for rule_text in ["Un seul prêt actif par équipement", "Hors service : prêt interdit",
                          "Retour enregistré une seule fois", "Historique conservé"]:
            rule_row = ctk.CTkFrame(right_card, fg_color="transparent")
            rule_row.pack(fill="x", padx=22, pady=10)
            lbl(rule_row, "✓", 14, "bold", GREEN).pack(side="left", padx=(0, 10))
            lbl(rule_row, rule_text, 11).pack(side="left")
        ctk.CTkLabel(right_card, text="  Fonctionnement hors ligne  ", fg_color="#e3f5e8", text_color=GREEN, corner_radius=12,
                     font=ctk.CTkFont(size=11, weight="bold")).pack(anchor="w", padx=22, pady=(20, 22))

    def refresh(self):
        for label, value in stats().items(): self.stats[label].configure(text=str(value))
        self.table.set([[loan["ename"], loan["bname"], format_date(loan["start"]), format_date(loan["due"])]
                        for loan in active_loans()])