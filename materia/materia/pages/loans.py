"""05 · Prêts et retours"""
from datetime import date, timedelta
from tkinter import messagebox
import customtkinter as ctk
from core.db import q, inventory, availability, loan_ref, parse, FMT, STATES, LOANS_SQL, RuleError
from core.ui import *


# ===================== BACKEND =====================
def options():
    """Listes pour les combos : emprunteurs, équipements disponibles, prêts actifs."""
    b = {f"{r['name']} · {r['email']}": r["id"] for r in q("SELECT * FROM borrowers ORDER BY name")}
    e = {f"{r['ref']} · {r['name']}": r["id"] for r in inventory() if availability(r) == "Disponible"}
    l = {f"{loan_ref(x)} · {x['ename']}": x for x in q(LOANS_SQL + "WHERE l.status='En cours' ORDER BY l.id")}
    return b, e, l


def create_loan(borrower_id, equipment_id, start, due, reason=""):
    if not borrower_id or not equipment_id:
        raise RuleError("Champs obligatoires", "Choisissez un emprunteur et un équipement.")
    try:
        st, du = parse(start), parse(due)
    except ValueError:
        raise RuleError("Dates invalides", "Format attendu : JJ.MM.AAAA")
    if du < st: raise RuleError("Dates incohérentes", "Le retour prévu précède le départ.")
    eq = q("SELECT state,(SELECT COUNT(*) FROM loans WHERE equipment_id=e.id AND status='En cours') n "
           "FROM equipments e WHERE id=?", (equipment_id,))[0]
    if eq["n"]: raise RuleError("Refusé", "Cet équipement est déjà emprunté.")
    if eq["state"] != "Bon état": raise RuleError("Refusé", f"Équipement « {eq['state']} » : prêt interdit.")
    q("INSERT INTO loans(equipment_id,borrower_id,start,due,reason) VALUES(?,?,?,?,?)",
      (equipment_id, borrower_id, st.isoformat(), du.isoformat(), reason.strip()))


def return_loan(loan, ret_date, state):
    if not loan: raise RuleError("Aucun prêt", "Aucun prêt actif sélectionné.")
    try:
        rd = parse(ret_date)
    except ValueError:
        raise RuleError("Date invalide", "Format attendu : JJ.MM.AAAA")
    if rd.isoformat() < loan["start"]: raise RuleError("Dates incohérentes", "Retour avant le départ.")
    if q("SELECT status FROM loans WHERE id=?", (loan["id"],))[0]["status"] != "En cours":
        raise RuleError("Refusé", "Ce retour a déjà été enregistré.")
    q("UPDATE loans SET status='Terminé',returned=?,return_state=? WHERE id=?", (rd.isoformat(), state, loan["id"]))
    q("UPDATE equipments SET state=? WHERE id=?", (state, loan["equipment_id"]))


# ===================== FRONTEND =====================
class Loans(Page):
    ttl, sub = "Prêts et retours", "Créer un prêt, contrôler les règles puis enregistrer le retour."

    def build(s):
        s.main.grid_columnconfigure(0, weight=3)
        s.main.grid_columnconfigure(1, weight=2)
        L = card(s.main)
        L.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 8))
        lbl(L, "Nouveau prêt", 15, "bold").pack(anchor="w", padx=22, pady=(20, 12))
        box = ctk.CTkFrame(L, fg_color="transparent")
        box.pack(fill="x", padx=22, pady=(0, 20))
        f, s.b = field(box, "Emprunteur", combo(["Choisir un emprunteur"])); f.pack(fill="x", pady=6)
        f, s.e = field(box, "Équipement disponible", combo(["Choisir un équipement"])); f.pack(fill="x", pady=6)
        dr = ctk.CTkFrame(box, fg_color="transparent"); dr.pack(fill="x", pady=6)
        dr.grid_columnconfigure((0, 1), weight=1)
        f, s.start = field(dr, "Date de départ", ent()); f.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        f, s.due = field(dr, "Retour prévu", ent()); f.grid(row=0, column=1, sticky="ew")
        f, s.reason = field(box, "Motif (facultatif)", ent("Cours / atelier / projet")); f.pack(fill="x", pady=6)
        ok = ctk.CTkFrame(box, fg_color="#e3f5e8", corner_radius=8)
        ok.pack(fill="x", pady=12)
        lbl(ok, "✓ Vérifications avant enregistrement", 11, "bold", GREEN).pack(anchor="w", padx=16, pady=(10, 0))
        lbl(ok, "Aucun prêt actif · équipement en état autorisé.", 10, c=GREEN).pack(anchor="w", padx=16, pady=(0, 10))
        btn(box, "Enregistrer le prêt", s.save_loan).pack(anchor="w", pady=(6, 10))
        lbl(box, "Après retour : prêt clôturé, date et état enregistrés, équipement rendu disponible si son état le permet.",
            10, c=MUTED, wraplength=520, justify="left").pack(anchor="w")
        R = card(s.main)
        R.grid(row=0, column=1, sticky="new", padx=(8, 0), pady=(0, 16))
        lbl(R, "Règles bloquantes", 15, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        for i, t in enumerate(["Équipement déjà emprunté → refus", "Équipement hors service → refus",
                               "Dates incohérentes → refus", "Champs obligatoires → requis"], 1):
            r = ctk.CTkFrame(R, fg_color="transparent"); r.pack(fill="x", padx=22, pady=7)
            ctk.CTkLabel(r, text=str(i), width=25, height=23, corner_radius=6, fg_color="#fbe5e4", text_color=RED,
                         font=ctk.CTkFont(size=11, weight="bold")).pack(side="left", padx=(0, 12))
            lbl(r, t, 11).pack(side="left")
        lbl(R, "", 4).pack(pady=6)
        B = card(s.main)
        B.grid(row=1, column=1, sticky="new", padx=(8, 0))
        lbl(B, "Enregistrer un retour", 15, "bold").pack(anchor="w", padx=22, pady=(20, 8))
        rb = ctk.CTkFrame(B, fg_color="transparent"); rb.pack(fill="x", padx=22, pady=(0, 20))
        f, s.loan = field(rb, "Prêt actif", combo(["—"])); f.pack(fill="x", pady=6)
        rr = ctk.CTkFrame(rb, fg_color="transparent"); rr.pack(fill="x", pady=6)
        rr.grid_columnconfigure((0, 1), weight=1)
        f, s.rdate = field(rr, "Date du retour", ent()); f.grid(row=0, column=0, sticky="ew", padx=(0, 12))
        f, s.rstate = field(rr, "État constaté", combo(STATES)); f.grid(row=0, column=1, sticky="ew")
        s.rstate.set(STATES[0])
        btn(rb, "Confirmer le retour", s.save_return).pack(fill="x", pady=(10, 0))

    def refresh(s):
        s.bmap, s.emap, s.lmap = options()
        for cb, m, ph in [(s.b, s.bmap, "Choisir un emprunteur"), (s.e, s.emap, "Choisir un équipement"), (s.loan, s.lmap, "—")]:
            cb.configure(values=list(m) or [ph]); cb.set(next(iter(m), "—") if cb is s.loan else ph)
        today = date.today()
        setv(s.start, today.strftime(FMT)); setv(s.due, (today + timedelta(days=7)).strftime(FMT))
        setv(s.rdate, today.strftime(FMT)); setv(s.reason, "")

    def save_loan(s):
        if safe(create_loan, s.bmap.get(s.b.get()), s.emap.get(s.e.get()), s.start.get(), s.due.get(), s.reason.get())[0]:
            messagebox.showinfo("Prêt enregistré", "Le prêt a bien été créé.")
            s.refresh()

    def save_return(s):
        if safe(return_loan, s.lmap.get(s.loan.get()), s.rdate.get(), s.rstate.get())[0]:
            messagebox.showinfo("Retour enregistré", "Prêt clôturé.")
            s.refresh()
