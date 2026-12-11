"""06 · Historique"""
from datetime import date, timedelta
from tkinter import messagebox
import customtkinter as ctk
from core.db import q, d, loan_ref, LOANS_SQL
from core.ui import *

PERIODS = {"Toutes les dates": None, "7 derniers jours": 7, "30 derniers jours": 30}


# ===================== BACKEND =====================
def list_history(term="", period="Toutes les dates", status="Tous"):
    term, days = term.strip().lower(), PERIODS.get(period)
    lim = (date.today() - timedelta(days=days)).isoformat() if days else ""
    return [l for l in q(LOANS_SQL + "ORDER BY l.id DESC")
            if term in f"{loan_ref(l)} {l['ename']} {l['bname']}".lower()
            and status in ("Tous", l["status"]) and l["start"] >= lim]


def cancel_loan(loan_id):
    q("UPDATE loans SET status='Annulé' WHERE id=? AND status='En cours'", (loan_id,))
# Aucune suppression : l'historique est conservé.


# ===================== FRONTEND =====================
class History(Page):
    ttl, sub = "Historique des prêts", "Consulter les prêts passés, actifs et leur état de clôture."

    def build(s):
        c = card(s.main)
        c.pack(fill="x", pady=(0, 16))
        r = ctk.CTkFrame(c, fg_color="transparent"); r.pack(fill="x", padx=22, pady=16)
        r.grid_columnconfigure((0, 1, 2), weight=1)
        f, s.search = field(r, "Recherche", ent("Référence, équipement ou emprunteur…")); f.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        f, s.per = field(r, "Période", combo(list(PERIODS))); f.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        f, s.st = field(r, "Statut", combo(["Tous", "En cours", "Terminé", "Annulé"])); f.grid(row=0, column=2, sticky="ew", padx=(0, 16))
        s.per.set("Toutes les dates"); s.st.set("Tous")
        btn(r, "Appliquer", s.refresh, width=130).grid(row=0, column=3, sticky="s")
        c = s.card("Historique complet")
        s.t = Table(c, ["Référence", "Équipement", "Emprunteur", "Départ", "Retour", "Statut", "Action"], [2, 3, 3, 2, 2, 2, 2])
        s.t.pack(fill="x", padx=22)
        lbl(c, "Les prêts terminés et annulés restent consultables : aucune suppression ne détruit l'historique.", 11, c=MUTED).pack(
            anchor="w", padx=22, pady=(14, 18))

    def details(s, l):
        messagebox.showinfo(loan_ref(l), f"Équipement : {l['eref']} · {l['ename']}\nEmprunteur : {l['bname']}\n"
                            f"Départ : {d(l['start'])}\nRetour prévu : {d(l['due'])}\nRetour effectif : {d(l['returned'])}\n"
                            f"État au retour : {l['return_state'] or '—'}\nMotif : {l['reason'] or '—'}\nStatut : {l['status']}")

    def cancel(s, l):
        if messagebox.askyesno("Annuler le prêt", f"Annuler {loan_ref(l)} ?"):
            cancel_loan(l["id"]); s.refresh()

    def refresh(s):
        rows = []
        for l in list_history(s.search.get(), s.per.get(), s.st.get()):
            acts = [("Détails", lambda l=l: s.details(l))] + ([("Annuler", lambda l=l: s.cancel(l))] if l["status"] == "En cours" else [])
            rows.append([loan_ref(l), l["ename"], l["bname"], d(l["start"]), d(l["returned"]),
                         ("badge", l["status"], KIND[l["status"]]), ("btns", acts)])
        s.t.set(rows)
