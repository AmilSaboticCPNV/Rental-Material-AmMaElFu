"""03 · Équipements"""
import sqlite3
from tkinter import messagebox
import customtkinter as ctk
from core.db import q, inventory, availability, RuleError, STATES
from core.ui import *

ALL_CATS = "Toutes les catégories"


# ===================== BACKEND =====================
def category_names():
    return [r["name"] for r in q("SELECT name FROM categories ORDER BY name")]


def list_equipments(term="", cat=ALL_CATS, avail="Tous"):
    term, out = term.strip().lower(), []
    for r in inventory():
        a = availability(r)
        if term and term not in (r["ref"] + " " + r["name"]).lower(): continue
        if cat not in (ALL_CATS, r["cat"]) or avail not in ("Tous", a): continue
        out.append((r, a))
    return out


def save_equipment(eid, ref, name, cat_name, state):
    ref, name = ref.strip(), name.strip()
    if not ref or not name: raise RuleError("Champs requis", "Référence et désignation obligatoires.")
    if state not in STATES: raise RuleError("État invalide", "État non reconnu.")
    cid = q("SELECT id FROM categories WHERE name=?", (cat_name,))
    if not cid: raise RuleError("Catégorie obligatoire", "Choisissez une catégorie valide.")
    try:
        if eid: q("UPDATE equipments SET ref=?,name=?,category_id=?,state=? WHERE id=?", (ref, name, cid[0]["id"], state, eid))
        else: q("INSERT INTO equipments(ref,name,category_id,state) VALUES(?,?,?,?)", (ref, name, cid[0]["id"], state))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cette référence existe déjà.")


# ===================== FRONTEND =====================
class Equipments(Page):
    ttl, sub = "Équipements", "Référencer chaque objet individuellement et suivre son état."
    act = ("＋ Nouvel équipement", lambda s: s.dialog())

    def build(s):
        c = card(s.main)
        c.pack(fill="x", pady=(0, 16))
        r = ctk.CTkFrame(c, fg_color="transparent")
        r.pack(fill="x", padx=22, pady=16)
        r.grid_columnconfigure((0, 1, 2), weight=1)
        f, s.search = field(r, "Recherche", ent("Référence ou désignation…")); f.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        f, s.cat = field(r, "Catégorie", combo([ALL_CATS])); f.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        f, s.av = field(r, "État / disponibilité", combo(["Tous", "Disponible", "Emprunté", "Indisponible"]))
        f.grid(row=0, column=2, sticky="ew", padx=(0, 16))
        s.av.set("Tous"); s.cat.set(ALL_CATS)
        btn(r, "Filtrer", s.refresh, width=110).grid(row=0, column=3, sticky="s")
        c = s.card("Inventaire")
        s.t = Table(c, ["Référence", "Désignation", "Catégorie", "État", "Disponibilité", "Action"], [2, 3, 2, 2, 2, 1])
        s.t.pack(fill="x", padx=22, pady=(0, 14))
        c = s.card("Validation")
        lbl(c, "Référence unique · catégorie obligatoire · état contrôlé · matériel hors service exclu de la liste des prêts.",
            11, c=MUTED).pack(anchor="w", padx=22, pady=(0, 18))

    def dialog(s, row=None):
        cats = category_names()
        if not cats: return messagebox.showwarning("Catégorie requise", "Créez d'abord une catégorie.")
        w = ctk.CTkToplevel(s.app)
        w.title("Équipement"); w.geometry("380x430"); w.configure(fg_color=BG); w.after(150, w.grab_set)
        box = ctk.CTkFrame(w, fg_color="transparent")
        box.pack(fill="both", expand=True, padx=24, pady=20)
        ws = {}
        for k, cap, mk in [("ref", "Référence", ent("AV-025")), ("name", "Désignation", ent("Canon EOS 250D")),
                           ("cat", "Catégorie", combo(cats)), ("state", "État", combo(STATES))]:
            f, ws[k] = field(box, cap, mk)
            f.pack(fill="x", pady=6)
        setv(ws["cat"], row["cat"] if row else cats[0]); setv(ws["state"], row["state"] if row else STATES[0])
        if row: setv(ws["ref"], row["ref"]); setv(ws["name"], row["name"])

        def save():
            ok, _ = safe(save_equipment, row["id"] if row else None, ws["ref"].get(), ws["name"].get(),
                         ws["cat"].get(), ws["state"].get())
            if ok: w.destroy(); s.refresh()
        btn(box, "Enregistrer", save).pack(fill="x", pady=(16, 0))

    def refresh(s):
        s.cat.configure(values=[ALL_CATS] + category_names())
        s.t.set([[r["ref"], r["name"], r["cat"], r["state"], ("badge", a, KIND[a]),
                  ("btns", [("Modifier", lambda r=r: s.dialog(r))])]
                 for r, a in list_equipments(s.search.get(), s.cat.get(), s.av.get())])
