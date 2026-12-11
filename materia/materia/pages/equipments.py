"""03 · Équipements"""
import sqlite3
from tkinter import messagebox
import customtkinter as ctk
from core.db import q as run_query, inventory, availability, RuleError, STATES
from core.ui import *

ALL_CATS = "Toutes les catégories"


# ===================== BACKEND =====================
def category_names():
    return [row["name"] for row in run_query("SELECT name FROM categories ORDER BY name")]


def list_equipments(term="", category=ALL_CATS, availability_filter="Tous"):
    term, results = term.strip().lower(), []
    for equipment in inventory():
        status = availability(equipment)
        if term and term not in (equipment["ref"] + " " + equipment["name"]).lower(): continue
        if category not in (ALL_CATS, equipment["cat"]) or availability_filter not in ("Tous", status): continue
        results.append((equipment, status))
    return results


def save_equipment(equipment_id, ref, name, category_name, state):
    ref, name = ref.strip(), name.strip()
    if not ref or not name: raise RuleError("Champs requis", "Référence et désignation obligatoires.")
    if state not in STATES: raise RuleError("État invalide", "État non reconnu.")
    category_rows = run_query("SELECT id FROM categories WHERE name=?", (category_name,))
    if not category_rows: raise RuleError("Catégorie obligatoire", "Choisissez une catégorie valide.")
    category_id = category_rows[0]["id"]
    try:
        if equipment_id: run_query("UPDATE equipments SET ref=?,name=?,category_id=?,state=? WHERE id=?",
                                   (ref, name, category_id, state, equipment_id))
        else: run_query("INSERT INTO equipments(ref,name,category_id,state) VALUES(?,?,?,?)",
                        (ref, name, category_id, state))
    except sqlite3.IntegrityError:
        raise RuleError("Doublon", "Cette référence existe déjà.")


# ===================== FRONTEND =====================
class Equipments(Page):
    ttl, sub = "Équipements", "Référencer chaque objet individuellement et suivre son état."
    act = ("＋ Nouvel équipement", lambda page: page.dialog())

    def build(self):
        filter_card = card(self.main)
        filter_card.pack(fill="x", pady=(0, 16))
        filter_row = ctk.CTkFrame(filter_card, fg_color="transparent")
        filter_row.pack(fill="x", padx=22, pady=16)
        filter_row.grid_columnconfigure((0, 1, 2), weight=1)
        field_frame, self.search = field(filter_row, "Recherche", ent("Référence ou désignation…"))
        field_frame.grid(row=0, column=0, sticky="ew", padx=(0, 16))
        field_frame, self.category_filter = field(filter_row, "Catégorie", combo([ALL_CATS]))
        field_frame.grid(row=0, column=1, sticky="ew", padx=(0, 16))
        field_frame, self.availability_filter = field(filter_row, "État / disponibilité",
                                                      combo(["Tous", "Disponible", "Emprunté", "Indisponible"]))
        field_frame.grid(row=0, column=2, sticky="ew", padx=(0, 16))
        self.availability_filter.set("Tous"); self.category_filter.set(ALL_CATS)
        btn(filter_row, "Filtrer", self.refresh, width=110).grid(row=0, column=3, sticky="s")
        inventory_card = self.card("Inventaire")
        self.table = Table(inventory_card, ["Référence", "Désignation", "Catégorie", "État", "Disponibilité", "Action"],
                           [2, 3, 2, 2, 2, 1])
        self.table.pack(fill="x", padx=22, pady=(0, 14))
        validation_card = self.card("Validation")
        lbl(validation_card, "Référence unique · catégorie obligatoire · état contrôlé · matériel hors service exclu de la liste des prêts.",
            11, c=MUTED).pack(anchor="w", padx=22, pady=(0, 18))

    def dialog(self, row=None):
        categories = category_names()
        if not categories: return messagebox.showwarning("Catégorie requise", "Créez d'abord une catégorie.")
        window = ctk.CTkToplevel(self.app)
        window.title("Équipement"); window.geometry("380x430"); window.configure(fg_color=BG)
        window.after(150, window.grab_set)
        form = ctk.CTkFrame(window, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=24, pady=20)
        widgets = {}
        for key, caption, make_widget in [("ref", "Référence", ent("AV-025")), ("name", "Désignation", ent("Canon EOS 250D")),
                                          ("cat", "Catégorie", combo(categories)), ("state", "État", combo(STATES))]:
            field_frame, widgets[key] = field(form, caption, make_widget)
            field_frame.pack(fill="x", pady=6)
        setv(widgets["cat"], row["cat"] if row else categories[0])
        setv(widgets["state"], row["state"] if row else STATES[0])
        if row: setv(widgets["ref"], row["ref"]); setv(widgets["name"], row["name"])

        def save():
            success, _ = safe(save_equipment, row["id"] if row else None, widgets["ref"].get(), widgets["name"].get(),
                              widgets["cat"].get(), widgets["state"].get())
            if success: window.destroy(); self.refresh()
        btn(form, "Enregistrer", save).pack(fill="x", pady=(16, 0))

    def refresh(self):
        self.category_filter.configure(values=[ALL_CATS] + category_names())
        self.table.set([[equipment["ref"], equipment["name"], equipment["cat"], equipment["state"],
                         ("badge", status, KIND[status]),
                         ("btns", [("Modifier", lambda equipment=equipment: self.dialog(equipment))])]
                        for equipment, status in list_equipments(self.search.get(), self.category_filter.get(),
                                                                 self.availability_filter.get())])