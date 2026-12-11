"""05 · Prêts et retours"""
from datetime import date, timedelta
from tkinter import messagebox
import customtkinter as ctk
from core.db import q as run_query, inventory, availability, loan_ref, parse, FMT, STATES, LOANS_SQL, RuleError
from core.ui import *


# ===================== BACKEND =====================
def options():
    """Listes pour les combos : emprunteurs, équipements disponibles, prêts actifs."""
    borrowers = {f"{row['name']} · {row['email']}": row["id"] for row in run_query("SELECT * FROM borrowers ORDER BY name")}
    equipments = {f"{equipment['ref']} · {equipment['name']}": equipment["id"]
                  for equipment in inventory() if availability(equipment) == "Disponible"}
    active_loans = {f"{loan_ref(loan)} · {loan['ename']}": loan
                    for loan in run_query(LOANS_SQL + "WHERE l.status='En cours' ORDER BY l.id")}
    return borrowers, equipments, active_loans


def create_loan(borrower_id, equipment_id, start, due, reason=""):
    if not borrower_id or not equipment_id:
        raise RuleError("Champs obligatoires", "Choisissez un emprunteur et un équipement.")
    try:
        start_date, due_date = parse(start), parse(due)
    except ValueError:
        raise RuleError("Dates invalides", "Format attendu : JJ.MM.AAAA")
    if due_date < start_date: raise RuleError("Dates incohérentes", "Le retour prévu précède le départ.")
    equipment = run_query("SELECT state,(SELECT COUNT(*) FROM loans WHERE equipment_id=e.id AND status='En cours') n "
                          "FROM equipments e WHERE id=?", (equipment_id,))[0]
    if equipment["n"]: raise RuleError("Refusé", "Cet équipement est déjà emprunté.")
    if equipment["state"] != "Bon état": raise RuleError("Refusé", f"Équipement « {equipment['state']} » : prêt interdit.")
    run_query("INSERT INTO loans(equipment_id,borrower_id,start,due,reason) VALUES(?,?,?,?,?)",
              (equipment_id, borrower_id, start_date.isoformat(), due_date.isoformat(), reason.strip()))


def return_loan(loan, return_date, state):
    if not loan: raise RuleError("Aucun prêt", "Aucun prêt actif sélectionné.")
    try:
        parsed_return_date = parse(return_date)
    except ValueError:
        raise RuleError("Date invalide", "Format attendu : JJ.MM.AAAA")
    if parsed_return_date.isoformat() < loan["start"]: raise RuleError("Dates incohérentes", "Retour avant le départ.")
    if run_query("SELECT status FROM loans WHERE id=?", (loan["id"],))[0]["status"] != "En cours":
        raise RuleError("Refusé", "Ce retour a déjà été enregistré.")
    run_query("UPDATE loans SET status='Terminé',returned=?,return_state=? WHERE id=?",
              (parsed_return_date.isoformat(), state, loan["id"]))
    run_query("UPDATE equipments SET state=? WHERE id=?", (state, loan["equipment_id"]))


# ===================== FRONTEND =====================
class Loans(Page):
    ttl, sub = "Prêts et retours", "Créer un prêt, contrôler les règles puis enregistrer le retour."

    def build(self):
        self.main.grid_columnconfigure(0, weight=3)
        self.main.grid_columnconfigure(1, weight=2)

        # --- Colonne gauche : nouveau prêt ---
        new_loan_card = card(self.main)
        new_loan_card.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 8))
        lbl(new_loan_card, "Nouveau prêt", 15, "bold").pack(anchor="w", padx=22, pady=(20, 12))
        form = ctk.CTkFrame(new_loan_card, fg_color="transparent")
        form.pack(fill="x", padx=22, pady=(0, 20))
        field_frame, self.borrower_combo = field(form, "Emprunteur", combo(["Choisir un emprunteur"]))
        field_frame.pack(fill="x", pady=6)
        field_frame, self.equipment_combo = field(form, "Équipement disponible", combo(["Choisir un équipement"]))
        field_frame.pack(fill="x", pady=6)
        date_row = ctk.CTkFrame(form, fg_color="transparent"); date_row.pack(fill="x", pady=6)
        date_row.grid_columnconfigure((0, 1), weight=1)
        field_frame, self.start = field(date_row, "Date de départ", ent())
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        field_frame, self.due = field(date_row, "Retour prévu", ent())
        field_frame.grid(row=0, column=1, sticky="ew")
        field_frame, self.reason = field(form, "Motif (facultatif)", ent("Cours / atelier / projet"))
        field_frame.pack(fill="x", pady=6)
        checks_frame = ctk.CTkFrame(form, fg_color="#e3f5e8", corner_radius=8)
        checks_frame.pack(fill="x", pady=12)
        lbl(checks_frame, "✓ Vérifications avant enregistrement", 11, "bold", GREEN).pack(anchor="w", padx=16, pady=(10, 0))
        lbl(checks_frame, "Aucun prêt actif · équipement en état autorisé.", 10, c=GREEN).pack(anchor="w", padx=16, pady=(0, 10))
        btn(form, "Enregistrer le prêt", self.save_loan).pack(anchor="w", pady=(6, 10))
        lbl(form, "Après retour : prêt clôturé, date et état enregistrés, équipement rendu disponible si son état le permet.",
            10, c=MUTED, wraplength=520, justify="left").pack(anchor="w")

        # --- Colonne droite, haut : règles bloquantes ---
        rules_card = card(self.main)
        rules_card.grid(row=0, column=1, sticky="new", padx=(8, 0), pady=(0, 16))
        lbl(rules_card, "Règles bloquantes", 15, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        for number, rule_text in enumerate(["Équipement déjà emprunté → refus", "Équipement hors service → refus",
                                            "Dates incohérentes → refus", "Champs obligatoires → requis"], 1):
            rule_row = ctk.CTkFrame(rules_card, fg_color="transparent"); rule_row.pack(fill="x", padx=22, pady=7)
            ctk.CTkLabel(rule_row, text=str(number), width=25, height=23, corner_radius=6, fg_color="#fbe5e4", text_color=RED,
                         font=ctk.CTkFont(size=11, weight="bold")).pack(side="left", padx=(0, 12))
            lbl(rule_row, rule_text, 11).pack(side="left")
        lbl(rules_card, "", 4).pack(pady=6)

        # --- Colonne droite, bas : retour ---
        return_card = card(self.main)
        return_card.grid(row=1, column=1, sticky="new", padx=(8, 0))
        lbl(return_card, "Enregistrer un retour", 15, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        return_form = ctk.CTkFrame(return_card, fg_color="transparent"); return_form.pack(fill="x", padx=22, pady=(0, 20))
        field_frame, self.loan_combo = field(return_form, "Prêt actif", combo(["—"]))
        field_frame.pack(fill="x", pady=6)
        return_row = ctk.CTkFrame(return_form, fg_color="transparent"); return_row.pack(fill="x", pady=6)
        return_row.grid_columnconfigure((0, 1), weight=1)
        field_frame, self.return_date = field(return_row, "Date du retour", ent())
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        field_frame, self.return_state = field(return_row, "État constaté", combo(STATES))
        field_frame.grid(row=0, column=1, sticky="ew")
        self.return_state.set(STATES[0])
        btn(return_form, "Confirmer le retour", self.save_return).pack(fill="x", pady=(10, 0))

    def refresh(self):
        self.borrowers_by_label, self.equipments_by_label, self.loans_by_label = options()
        for combo_widget, mapping, placeholder in [
                (self.borrower_combo, self.borrowers_by_label, "Choisir un emprunteur"),
                (self.equipment_combo, self.equipments_by_label, "Choisir un équipement"),
                (self.loan_combo, self.loans_by_label, "—")]:
            combo_widget.configure(values=list(mapping) or [placeholder])
            combo_widget.set(next(iter(mapping), "—") if combo_widget is self.loan_combo else placeholder)
        today = date.today()
        setv(self.start, today.strftime(FMT)); setv(self.due, (today + timedelta(days=7)).strftime(FMT))
        setv(self.return_date, today.strftime(FMT)); setv(self.reason, "")

    def save_loan(self):
        success, _ = safe(create_loan, self.borrowers_by_label.get(self.borrower_combo.get()),
                          self.equipments_by_label.get(self.equipment_combo.get()),
                          self.start.get(), self.due.get(), self.reason.get())
        if success:
            messagebox.showinfo("Prêt enregistré", "Le prêt a bien été créé.")
            self.refresh()

    def save_return(self):
        success, _ = safe(return_loan, self.loans_by_label.get(self.loan_combo.get()),
                          self.return_date.get(), self.return_state.get())
        if success:
            messagebox.showinfo("Retour enregistré", "Prêt clôturé.")
            self.refresh()