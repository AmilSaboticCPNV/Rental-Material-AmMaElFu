"""04 · Emprunteurs"""
import sqlite3
import customtkinter as ctk
from core.db import q as run_query, RuleError
from core.ui import *


# ===================== BACKEND =====================
def list_borrowers(term=""):
    term = term.strip().lower()
    rows = run_query("SELECT b.*,(SELECT COUNT(*) FROM loans l WHERE l.borrower_id=b.id AND l.status='En cours') n "
                     "FROM borrowers b ORDER BY name")
    return [row for row in rows if term in (row["name"] + " " + row["email"]).lower()]


def save_borrower(borrower_id, name, email, phone):
    name, email, phone = name.strip(), email.strip(), phone.strip()
    if not name or "@" not in email: raise RuleError("Champs requis", "Nom et e-mail valide obligatoires.")
    try:
        if borrower_id: run_query("UPDATE borrowers SET name=?,email=?,phone=? WHERE id=?", (name, email, phone, borrower_id))
        else: run_query("INSERT INTO borrowers(name,email,phone) VALUES(?,?,?)", (name, email, phone))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cet e-mail est déjà enregistré.")
# Pas de suppression : l'historique des prêts doit rester intact.


# ===================== FRONTEND =====================
class Borrowers(Page):
    ttl, sub = "Emprunteurs", "Inscrire, rechercher et mettre à jour les coordonnées des personnes."
    act = ("＋ Nouvel emprunteur", lambda page: page.reset())

    def build(self):
        self.editing_id = None

        form_card = self.card("Fiche emprunteur")
        form_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        form_frame.pack(fill="x", padx=22, pady=(0, 20))
        form_frame.grid_columnconfigure((0, 1, 2), weight=1)

        field_frame, self.name_entry = field(form_frame, "Nom et prénom", ent("Léa Martin"))
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 16))

        field_frame, self.email_entry = field(form_frame, "E-mail", ent("lea.martin@exemple.ch"))
        field_frame.grid(row=0, column=1, sticky="ew", padx=(0, 16))

        field_frame, self.phone_entry = field(form_frame, "Téléphone", ent("079 123 45 67"))
        field_frame.grid(row=0, column=2, sticky="ew", padx=(0, 16))

        btn(form_frame, "Enregistrer", self.save, width=150).grid(row=1, column=2, sticky="e", pady=(14, 0), padx=(0, 16))

        list_card = self.card("Personnes enregistrées")

        field_frame, self.search = field(list_card, "Rechercher", ent("Nom, prénom ou e-mail…"))
        field_frame.pack(fill="x", padx=22, pady=(0, 12))
        self.search.bind("<KeyRelease>", lambda event: self.refresh())

        self.table = Table(list_card, ["Nom", "E-mail", "Téléphone", "Prêts actifs", "Action"], [3, 4, 3, 2, 1])
        self.table.pack(fill="x", padx=22)
        lbl(list_card, "Un emprunteur ayant un historique de prêts ne doit pas être supprimé physiquement.", 11, c=MUTED).pack(
            anchor="w", padx=22, pady=(14, 18))

    def reset(self):
        self.editing_id = None
        for widget in (self.name_entry, self.email_entry, self.phone_entry): setv(widget, "")

    def save(self):
        success, _ = safe(save_borrower, self.editing_id, self.name_entry.get(), self.email_entry.get(), self.phone_entry.get())
        if success:
            self.reset(); self.refresh()

    def edit(self, row):
        self.editing_id = row["id"]
        setv(self.name_entry, row["name"]); setv(self.email_entry, row["email"]); setv(self.phone_entry, row["phone"])

    def refresh(self):
        self.table.set([[row["name"], row["email"], row["phone"] or "", str(row["n"]),
                         ("btns", [("Modifier", lambda row=row: self.edit(row))])]
                        for row in list_borrowers(self.search.get())])