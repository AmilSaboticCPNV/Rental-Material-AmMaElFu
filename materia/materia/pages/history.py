"""06 · Historique"""
from datetime import date, timedelta
from tkinter import messagebox
import customtkinter as ctk
from core.db import q as run_query, d as format_date, loan_ref, LOANS_SQL
from core.ui import *

PERIODS = {"Toutes les dates": None, "7 derniers jours": 7, "30 derniers jours": 30}


# ===================== BACKEND =====================
def list_history(term="", period="Toutes les dates", status="Tous"):
    term, days = term.strip().lower(), PERIODS.get(period)
    limit_date = (date.today() - timedelta(days=days)).isoformat() if days else ""
    return [loan for loan in run_query(LOANS_SQL + "ORDER BY l.id DESC")
            if term in f"{loan_ref(loan)} {loan['ename']} {loan['bname']}".lower()
            and status in ("Tous", loan["status"]) and loan["start"] >= limit_date]


def cancel_loan(loan_id):
    run_query("UPDATE loans SET status='Annulé' WHERE id=? AND status='En cours'", (loan_id,))
# Aucune suppression : l'historique est conservé.


# ===================== FRONTEND =====================
class History(Page):
    ttl, sub = "Historique des prêts", "Consulter les prêts passés, actifs et leur état de clôture."

    def build(self):
        filter_card = card(self.main)
        filter_card.pack(fill="x", pady=(0, 16))
        filter_row = ctk.CTkFrame(filter_card, fg_color="transparent"); filter_row.pack(fill="x", padx=22, pady=16)
        filter_row.grid_columnconfigure((0, 1, 2), weight=1)
        field_frame, self.search = field(filter_row, "Recherche", ent("Référence, équipement ou emprunteur…"))
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        field_frame, self.period_combo = field(filter_row, "Période", combo(list(PERIODS)))
        field_frame.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        field_frame, self.status_combo = field(filter_row, "Statut", combo(["Tous", "En cours", "Terminé", "Annulé"]))
        field_frame.grid(row=0, column=2, sticky="ew", padx=(0, 16))
        self.period_combo.set("Toutes les dates"); self.status_combo.set("Tous")
        btn(filter_row, "Appliquer", self.refresh, width=130).grid(row=0, column=3, sticky="s")
        history_card = self.card("Historique complet")
        self.table = Table(history_card, ["Référence", "Équipement", "Emprunteur", "Départ", "Retour", "Statut", "Action"],
                           [2, 3, 3, 2, 2, 2, 2])
        self.table.pack(fill="x", padx=22)
        lbl(history_card, "Les prêts terminés et annulés restent consultables : aucune suppression ne détruit l'historique.",
            11, c=MUTED).pack(anchor="w", padx=22, pady=(14, 18))

    def details(self, loan):
        messagebox.showinfo(loan_ref(loan), f"Équipement : {loan['eref']} · {loan['ename']}\nEmprunteur : {loan['bname']}\n"
                            f"Départ : {format_date(loan['start'])}\nRetour prévu : {format_date(loan['due'])}\n"
                            f"Retour effectif : {format_date(loan['returned'])}\n"
                            f"État au retour : {loan['return_state'] or '—'}\nMotif : {loan['reason'] or '—'}\n"
                            f"Statut : {loan['status']}")

    def cancel(self, loan):
        if messagebox.askyesno("Annuler le prêt", f"Annuler {loan_ref(loan)} ?"):
            cancel_loan(loan["id"]); self.refresh()

    def refresh(self):
        rows = []
        for loan in list_history(self.search.get(), self.period_combo.get(), self.status_combo.get()):
            actions = [("Détails", lambda loan=loan: self.details(loan))]
            if loan["status"] == "En cours":
                actions.append(("Annuler", lambda loan=loan: self.cancel(loan)))
            rows.append([loan_ref(loan), loan["ename"], loan["bname"], format_date(loan["start"]),
                         format_date(loan["returned"]), ("badge", loan["status"], KIND[loan["status"]]),
                         ("btns", actions)])
        self.table.set(rows)