"""02 · Catégories"""
import sqlite3
from tkinter import messagebox
import customtkinter as ctk
from core.db import q, RuleError
from core.ui import *


# ===================== BACKEND =====================
def list_categories():
    return q("SELECT c.*,(SELECT COUNT(*) FROM equipments e WHERE e.category_id=c.id) n FROM categories c ORDER BY name")


def save_category(cid, name, desc):
    name, desc = name.strip(), desc.strip()
    if not name: raise RuleError("Champ requis", "Le nom est obligatoire.")
    try:
        if cid: q("UPDATE categories SET name=?,description=? WHERE id=?", (name, desc, cid))
        else: q("INSERT INTO categories(name,description) VALUES(?,?)", (name, desc))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cette catégorie existe déjà.")


def delete_category(cid):
    if q("SELECT COUNT(*) n FROM equipments WHERE category_id=?", (cid,))[0]["n"]:
        raise RuleError("Suppression interdite", "Des équipements utilisent encore cette catégorie.")
    q("DELETE FROM categories WHERE id=?", (cid,))


# ===================== FRONTEND =====================
class Categories(Page):
    ttl, sub = "Catégories de matériel", "Référentiel des familles d'équipements."
    act = ("＋ Nouvelle catégorie", lambda s: s.reset())

    def build(s):
        s.eid = None
        c = s.card("Créer / modifier une catégorie")
        r = ctk.CTkFrame(c, fg_color="transparent")
        r.pack(fill="x", padx=22, pady=(0, 20))
        r.grid_columnconfigure((0, 1), weight=1)
        f, s.name = field(r, "Nom", ent("Ex. : Audiovisuel"))
        f.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        f, s.desc = field(r, "Description", ent("Matériel photo, vidéo et son"))
        f.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        btn(r, "Enregistrer", s.save, width=150).grid(row=0, column=2, sticky="s")
        c = s.card("Catégories enregistrées")
        s.t = Table(c, ["Catégorie", "Description", "Équipements liés", "Action"], [3, 4, 2, 2])
        s.t.pack(fill="x", padx=22)
        lbl(c, "Suppression interdite si des équipements utilisent encore cette catégorie.", 11, c=MUTED).pack(
            anchor="w", padx=22, pady=(14, 18))

    def reset(s):
        s.eid = None
        setv(s.name, ""); setv(s.desc, "")

    def save(s):
        if safe(save_category, s.eid, s.name.get(), s.desc.get())[0]:
            s.reset(); s.refresh()

    def edit(s, r):
        s.eid = r["id"]; setv(s.name, r["name"]); setv(s.desc, r["description"])

    def delete(s, r):
        if messagebox.askyesno("Confirmer", f"Supprimer « {r['name']} » ?") and safe(delete_category, r["id"])[0]:
            s.refresh()

    def refresh(s):
        s.t.set([[r["name"], r["description"] or "", str(r["n"]),
                  ("btns", [("Modifier", lambda r=r: s.edit(r)), ("Supprimer", lambda r=r: s.delete(r))])]
                 for r in list_categories()])
