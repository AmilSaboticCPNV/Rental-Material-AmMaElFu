"""02 · Catégories"""
import sqlite3
from tkinter import messagebox
import customtkinter as ctk
from core.db import q as run_query, RuleError
from core.ui import *


# ===================== BACKEND =====================
def list_categories():
    return run_query("SELECT c.*,(SELECT COUNT(*) FROM equipments e WHERE e.category_id=c.id) n FROM categories c ORDER BY name")


def save_category(category_id, name, description):
    name, description = name.strip(), description.strip()
    if not name: raise RuleError("Champ requis", "Le nom est obligatoire.")
    try:
        if category_id: run_query("UPDATE categories SET name=?,description=? WHERE id=?", (name, description, category_id))
        else: run_query("INSERT INTO categories(name,description) VALUES(?,?)", (name, description))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cette catégorie existe déjà.")


def delete_category(category_id):
    if run_query("SELECT COUNT(*) n FROM equipments WHERE category_id=?", (category_id,))[0]["n"]:
        raise RuleError("Suppression interdite", "Des équipements utilisent encore cette catégorie.")
    run_query("DELETE FROM categories WHERE id=?", (category_id,))


# ===================== FRONTEND =====================
class Categories(Page):
    ttl, sub = "Catégories de matériel", "Référentiel des familles d'équipements."
    act = ("＋ Nouvelle catégorie", lambda page: page.reset())

    def build(self):
        self.editing_id = None
        form_card = self.card("Créer / modifier une catégorie")
        form_row = ctk.CTkFrame(form_card, fg_color="transparent")
        form_row.pack(fill="x", padx=22, pady=(0, 20))
        form_row.grid_columnconfigure((0, 1), weight=1)
        field_frame, self.name_entry = field(form_row, "Nom", ent("Ex. : Audiovisuel"))
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        field_frame, self.description_entry = field(form_row, "Description", ent("Matériel photo, vidéo et son"))
        field_frame.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        btn(form_row, "Enregistrer", self.save, width=150).grid(row=0, column=2, sticky="s")
        list_card = self.card("Catégories enregistrées")
        self.table = Table(list_card, ["Catégorie", "Description", "Équipements liés", "Action"], [3, 4, 2, 2])
        self.table.pack(fill="x", padx=22)
        lbl(list_card, "Suppression interdite si des équipements utilisent encore cette catégorie.", 11, c=MUTED).pack(
            anchor="w", padx=22, pady=(14, 18))

    def reset(self):
        self.editing_id = None
        setv(self.name_entry, ""); setv(self.description_entry, "")

    def save(self):
        success, _ = safe(save_category, self.editing_id, self.name_entry.get(), self.description_entry.get())
        if success:
            self.reset(); self.refresh()

    def edit(self, row):
        self.editing_id = row["id"]
        setv(self.name_entry, row["name"]); setv(self.description_entry, row["description"])

    def delete(self, row):
        if messagebox.askyesno("Confirmer", f"Supprimer « {row['name']} » ?") and safe(delete_category, row["id"])[0]:
            self.refresh()

    def refresh(self):
        self.table.set([[row["name"], row["description"] or "", str(row["n"]),
                         ("btns", [("Modifier", lambda row=row: self.edit(row)),
                                   ("Supprimer", lambda row=row: self.delete(row))])]
                        for row in list_categories()])