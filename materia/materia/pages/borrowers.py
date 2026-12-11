"""04 · Emprunteurs"""
import sqlite3
import customtkinter as ctk
from core.db import q, RuleError
from core.ui import *


# ===================== BACKEND =====================
def list_borrowers(term=""):
    term = term.strip().lower()
    rows = q("SELECT b.*,(SELECT COUNT(*) FROM loans l WHERE l.borrower_id=b.id AND l.status='En cours') n "
             "FROM borrowers b ORDER BY name")
    return [r for r in rows if term in (r["name"] + " " + r["email"]).lower()]


def save_borrower(bid, name, email, phone):
    name, email, phone = name.strip(), email.strip(), phone.strip()
    if not name or "@" not in email: raise RuleError("Champs requis", "Nom et e-mail valide obligatoires.")
    try:
        if bid: q("UPDATE borrowers SET name=?,email=?,phone=? WHERE id=?", (name, email, phone, bid))
        else: q("INSERT INTO borrowers(name,email,phone) VALUES(?,?,?)", (name, email, phone))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cet e-mail est déjà enregistré.")
# Pas de suppression : l'historique des prêts doit rester intact.


# ===================== FRONTEND =====================
class Borrowers(Page):
    ttl, sub = "Emprunteurs", "Inscrire, rechercher et mettre à jour les coordonnées des personnes."
    act = ("＋ Nouvel emprunteur", lambda s: s.reset())

    def build(s):

        s.eid = None
        card = s.card("Fiche emprunteur")
        borrower = ctk.CTkFrame(card, fg_color="transparent")
        borrower.pack(fill="x", padx=22, pady=(0, 20))
        borrower.grid_columnconfigure((0, 1, 2), weight=1)

        field_frame, s.name = field(borrower, "Nom et prénom",
        ent("Léa Martin")); field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 16))

        field_frame, s.mail = field(borrower, "E-mail",
        ent("lea.martin@exemple.ch")); field_frame.grid(row=0, column=1, sticky="ew", padx=(0, 16))

        field_frame, s.tel = field(borrower, "Téléphone",
        ent("079 123 45 67")); field_frame.grid(row=0, column=2, sticky="ew", padx=(0, 16))

        btn(borrower, "Enregistrer", s.save, width=150).grid(row=1, column=2, sticky="e", pady=(14, 0), padx=(0, 16))
        card = s.card("Personnes enregistrées")

        field_frame, s.search = field(card, "Rechercher", ent("Nom, prénom ou e-mail…"))
        field_frame.pack(fill="x", padx=22, pady=(0, 12))

        s.search.bind("<KeyRelease>", lambda e: s.refresh())
        s.t = Table(card, ["Nom", "E-mail", "Téléphone", "Prêts actifs", "Action"], [3, 4, 3, 2, 1])
        s.t.pack(fill="x", padx=22)
        lbl(card,  "Un emprunteur ayant un historique de prêts ne doit pas être supprimé physiquement.", 11, c=MUTED).pack(
            anchor="w", padx=22, pady=(14, 18))

    def reset(s):
        s.eid = None
        for widget in (s.name, s.mail, s.tel): setv(widget, "")

    def save(s):
        if safe(save_borrower, s.eid, s.name.get(), s.mail.get(), s.tel.get())[0]:
            s.reset(); s.refresh()

    def edit(s, r):
        s.eid = r["id"]; setv(s.name, r["name"]); setv(s.mail, r["email"]); setv(s.tel, r["phone"])

    def refresh(s):
        s.t.set([[r["name"], r["email"], r["phone"] or "", str(r["n"]), ("btns", [("Modifier", lambda r=r: s.edit(r))])]
                 for r in list_borrowers(s.search.get())])
