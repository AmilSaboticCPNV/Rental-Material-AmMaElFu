"""Frontend commun : thème (tokens Figma), widgets réutilisables, page de base."""
from tkinter import messagebox
import customtkinter as ctk
from core.db import RuleError

BG, SIDE, ACT, BORDER = "#f2f6fa", "#172940", "#29476b", "#dbe3eb"
PRIMARY, TEXT, MUTED = "#2961b0", "#172638", "#66788c"
GREEN, ORANGE, RED = "#218557", "#b86e1f", "#b23b38"
BADGE = {"ok": ("#e3f5e8", GREEN), "warn": ("#fdf0dc", ORANGE), "bad": ("#fbe5e4", RED), "off": ("#e8eef4", MUTED)}
KIND = {"Disponible": "ok", "Emprunté": "warn", "Indisponible": "bad",
        "En cours": "warn", "Terminé": "ok", "Annulé": "off"}


def safe(fn, *a, **k):
    """Appelle le backend ; affiche l'erreur métier. Retourne (ok, résultat)."""
    try:
        return True, fn(*a, **k)
    except RuleError as e:
        messagebox.showerror(e.title, e.msg)
        return False, None


def lbl(p, t, s=12, w="normal", c=TEXT, **k):
    return ctk.CTkLabel(p, text=t, font=ctk.CTkFont(size=s, weight=w), text_color=c, anchor="w", **k)


def btn(p, t, cmd, primary=True, **k):
    st = ({"fg_color": PRIMARY, "hover_color": "#1f4f94", "text_color": "white"} if primary else
          {"fg_color": "white", "hover_color": BG, "text_color": PRIMARY, "border_width": 1, "border_color": BORDER})
    return ctk.CTkButton(p, text=t, command=cmd, height=35, corner_radius=7,
                         font=ctk.CTkFont(size=12, weight="bold"), **st, **k)


def card(p): return ctk.CTkFrame(p, fg_color="white", border_width=1, border_color=BORDER, corner_radius=10)


def ent(ph=""):
    return lambda f: ctk.CTkEntry(f, placeholder_text=ph, height=35, fg_color="white", border_color=BORDER, text_color=TEXT)


def combo(vals):
    return lambda f: ctk.CTkComboBox(f, values=vals, height=35, state="readonly", fg_color="white",
                                     border_color=BORDER, text_color=TEXT, button_color=BORDER)


def field(p, cap, make):
    f = ctk.CTkFrame(p, fg_color="transparent")
    lbl(f, cap.upper(), 10, "bold", MUTED).pack(anchor="w")
    w = make(f)
    w.pack(fill="x", pady=(4, 0))
    return f, w


def setv(w, v):
    if isinstance(w, ctk.CTkEntry):
        w.delete(0, "end")
        if v: w.insert(0, v)
    else:
        w.set(v)


class Table(ctk.CTkFrame):
    """Cellules : str | ("badge", texte, kind) | ("btns", [(texte, commande), ...])"""
    def __init__(s, p, heads, weights):
        super().__init__(p, fg_color="transparent")
        s.heads = heads
        for i, w in enumerate(weights): s.grid_columnconfigure(i, weight=w, uniform="c")

    def cell(s, c):
        if isinstance(c, str): return lbl(s, c, 11)
        if c[0] == "badge":
            bg, fg = BADGE[c[2]]
            return ctk.CTkLabel(s, text=f"  {c[1]}  ", fg_color=bg, text_color=fg, corner_radius=12, height=23,
                                font=ctk.CTkFont(size=11, weight="bold"))
        f = ctk.CTkFrame(s, fg_color="transparent")
        for t, cmd in c[1]:
            ctk.CTkButton(f, text=t, command=cmd, width=0, height=24, fg_color="transparent", hover_color=BG,
                          text_color=PRIMARY, font=ctk.CTkFont(size=11, weight="bold")).pack(side="left")
        return f

    def set(s, rows):
        for w in s.winfo_children(): w.destroy()
        for i, h in enumerate(s.heads): lbl(s, h.upper(), 9, "bold", MUTED).grid(row=0, column=i, sticky="w", pady=(0, 6))
        r = 1
        for row in rows:
            ctk.CTkFrame(s, height=1, fg_color=BORDER).grid(row=r, column=0, columnspan=len(s.heads), sticky="ew")
            for i, c in enumerate(row): s.cell(c).grid(row=r + 1, column=i, sticky="w", pady=12)
            r += 2
        if not rows: lbl(s, "Aucun résultat.", 11, c=MUTED).grid(row=1, column=0, columnspan=len(s.heads), sticky="w")


class Page(ctk.CTkScrollableFrame):
    """Page de base : titre, sous-titre, bouton d'action, zone `main`. Surcharger build() et refresh()."""
    ttl, sub, act = "", "", None

    def __init__(s, app):
        super().__init__(app.body, fg_color=BG, corner_radius=0)
        s.app = app
        head = ctk.CTkFrame(s, fg_color="transparent")
        head.pack(fill="x", padx=28, pady=(24, 16))
        t = ctk.CTkFrame(head, fg_color="transparent")
        t.pack(side="left")
        lbl(t, s.ttl, 24, "bold").pack(anchor="w")
        lbl(t, s.sub, 11, c=MUTED).pack(anchor="w")
        if s.act: btn(head, s.act[0], lambda: s.act[1](s), width=170).pack(side="right")
        s.main = ctk.CTkFrame(s, fg_color="transparent")
        s.main.pack(fill="both", expand=True, padx=28, pady=(0, 24))
        s.build()

    def card(s, title, **k):
        c = card(s.main)
        c.pack(fill="x", pady=(0, 16), **k)
        lbl(c, title, 15, "bold").pack(anchor="w", padx=22, pady=(18, 10))
        return c

    def build(s): pass
    def refresh(s): pass
