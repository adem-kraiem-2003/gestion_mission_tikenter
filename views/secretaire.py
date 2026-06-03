import customtkinter as ctk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import datetime

from theme import (SIDEBAR_BG, SIDEBAR_HOVER, SIDEBAR_ACTIVE, SIDEBAR_BORDER,
                   SIDEBAR_TEXT, SIDEBAR_TEXT_ROLE, SIDEBAR_TEXT_EMAIL,
                   SIDEBAR_NAV_INACTIVE, SIDEBAR_DECON_TEXT, SIDEBAR_DECON_HOVER,
                   PRIMARY, PRIMARY_HOVER, PRIMARY_LIGHT,
                   DANGER, DANGER_HOVER, TEXT_PRIMARY, TEXT_MUTED,
                   BORDER, CAL_BG, CAL_SELECT)

# Import des modules de styles et logique
from views.shared.styles import apply_treeview_style
from views.secretaire_logic.patients import (
    charger_patients, rechercher_patients, remplir_formulaire, vider_formulaire,
    ajouter, modifier, supprimer
)
from views.secretaire_logic.rendezvous import (
    rafraichir_menu_patients, _appliquer_tri, _afficher_rdv, charger_rendezvous,
    filtrer_rendezvous, remplir_rdv, vider_rdv, _get_patient_id_selectionne,
    ajouter_rdv, modifier_rdv, supprimer_rdv
)
from views.secretaire_logic.notes import (
    charger_notes, _get_note_selectionnee, marquer_note_lue, supprimer_note_action
)


class SecretaireView(ctk.CTkToplevel):
    def __init__(self, master, user):
        super().__init__(master)
        self.user = user
        self.title("Gestion Clinique - Secretaire")
        self.geometry("1100x660")
        self.font_title = ctk.CTkFont(size=28, weight="bold")
        self.font_section = ctk.CTkFont(size=16, weight="bold")
        self.font_label = ctk.CTkFont(size=14)
        self.font_button = ctk.CTkFont(size=14, weight="bold")
        self.font_sidebar_title = ctk.CTkFont(size=24, weight="bold")
        self.font_sidebar = ctk.CTkFont(size=14)
        self.font_sidebar_small = ctk.CTkFont(size=12)
        self.content_padx = 32
        self.selected_id = None
        self.selected_rdv_id = None
        self.patients_liste = []
        self._build_ui()
        self.charger_patients()
        self.charger_rendezvous()
        self.charger_notes()
        self.afficher_page("patients")

    # ─── STRUCTURE PRINCIPALE ─────────────────────────────────────
    def _build_ui(self):
        # Sidebar gauche
        self.sidebar = ctk.CTkFrame(self, width=210, corner_radius=0,
                                     fg_color=SIDEBAR_BG, border_color=SIDEBAR_BORDER, border_width=1)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # Zone contenu droite
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.pack(side="left", fill="both", expand=True)

        self._apply_treeview_style()
        self._build_sidebar()
        self._build_pages()

    def _apply_treeview_style(self):
        apply_treeview_style(self)

    def _build_sidebar(self):
        # Titre
        ctk.CTkLabel(
            self.sidebar, text="Clinique",
            font=self.font_sidebar_title, text_color=SIDEBAR_TEXT
        ).pack(pady=(28, 4), padx=16)
        ctk.CTkLabel(
            self.sidebar, text="Secretaire",
            font=self.font_sidebar, text_color=SIDEBAR_TEXT_ROLE
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            self.sidebar, text=self.user["email"],
            font=self.font_sidebar_small, text_color=SIDEBAR_TEXT_EMAIL, wraplength=180
        ).pack(pady=(0, 20))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=SIDEBAR_BORDER).pack(fill="x", padx=16, pady=(0, 14))

        # Boutons navigation
        self.nav_buttons = {}
        nav_items = [
            ("patients",   "  Patients"),
            ("rendezvous", "  Rendez-vous"),
            ("notes",      "  Notes"),
        ]
        for key, label in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=label, anchor="w", height=48,
                corner_radius=8, fg_color="transparent",
                hover_color=SIDEBAR_HOVER, text_color=SIDEBAR_NAV_INACTIVE,
                font=self.font_sidebar,
                command=lambda k=key: self.afficher_page(k)
            )
            btn.pack(fill="x", padx=12, pady=5)
            self.nav_buttons[key] = btn

        # Deconnexion en bas
        ctk.CTkFrame(self.sidebar, height=1, fg_color=SIDEBAR_BORDER).pack(
            fill="x", padx=16, pady=12, side="bottom")
        ctk.CTkButton(
            self.sidebar, text="  Deconnexion", anchor="w", height=46,
            corner_radius=8, fg_color="transparent",
            hover_color=SIDEBAR_DECON_HOVER, text_color=SIDEBAR_DECON_TEXT,
            font=self.font_sidebar,
            command=self.destroy
        ).pack(fill="x", padx=12, pady=(0, 16), side="bottom")

    def _build_pages(self):
        self.pages = {}
        for key in ("patients", "rendezvous", "notes"):
            f = ctk.CTkFrame(self.main_frame, corner_radius=0, fg_color="transparent")
            f.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.pages[key] = f
        self._build_page_patients()
        self._build_page_rendezvous()
        self._build_page_notes()

    def afficher_page(self, key):
        for f in self.pages.values():
            f.lower()
        self.pages[key].lift()
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=SIDEBAR_ACTIVE, text_color=SIDEBAR_TEXT)
            else:
                btn.configure(fg_color="transparent", text_color=SIDEBAR_NAV_INACTIVE)

    # ─── PAGE PATIENTS ────────────────────────────────────────────
    def _build_page_patients(self):
        page = self.pages["patients"]
        ctk.CTkLabel(page, text="Patients", font=self.font_title).pack(
            anchor="w", padx=self.content_padx, pady=(30, 6))
        ctk.CTkLabel(page, text="Gestion des patients",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 14))

        # Recherche
        ctk.CTkLabel(page, text="Recherche", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        sf = ctk.CTkFrame(page, fg_color="transparent")
        sf.pack(fill="x", padx=self.content_padx, pady=(0, 14))
        ctk.CTkLabel(sf, text="Nom du patient:", font=self.font_label).pack(side="left", padx=(0, 8))
        self.search_entry = ctk.CTkEntry(
            sf, placeholder_text="Nom du patient...", width=360, height=36, font=self.font_label
        )
        self.search_entry.pack(side="left", padx=4)
        self.search_entry.bind("<KeyRelease>", self.rechercher_patients)
        ctk.CTkButton(
            sf, text="Tous", width=90, height=36, font=self.font_button,
            command=self.charger_patients
        ).pack(side="left", padx=6)

        # Formulaire
        ctk.CTkLabel(page, text="Formulaire patient", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        form = ctk.CTkFrame(page, fg_color="transparent")
        form.pack(fill="x", padx=self.content_padx, pady=(0, 10))
        ctk.CTkLabel(form, text="Nom:", font=self.font_label).grid(row=0, column=0, padx=8, pady=8)
        self.nom_entry = ctk.CTkEntry(
            form, placeholder_text="Nom complet", width=240, height=36, font=self.font_label
        )
        self.nom_entry.grid(row=0, column=1, padx=8, pady=8)
        ctk.CTkLabel(form, text="Age:", font=self.font_label).grid(row=0, column=2, padx=8, pady=8)
        self.age_entry = ctk.CTkEntry(
            form, placeholder_text="Age", width=90, height=36, font=self.font_label
        )
        self.age_entry.grid(row=0, column=3, padx=8, pady=8)
        ctk.CTkLabel(form, text="Tel:", font=self.font_label).grid(row=0, column=4, padx=8, pady=8)
        self.tel_entry = ctk.CTkEntry(
            form, placeholder_text="Telephone", width=200, height=36, font=self.font_label
        )
        self.tel_entry.grid(row=0, column=5, padx=8, pady=8)

        # Boutons
        ctk.CTkLabel(page, text="Actions", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        bf = ctk.CTkFrame(page, fg_color="transparent")
        bf.pack(fill="x", padx=self.content_padx, pady=(0, 10))
        ctk.CTkButton(
            bf, text="Ajouter", width=140, height=38,
            font=self.font_button, command=self.ajouter
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Modifier", width=140, height=38,
            font=self.font_button, command=self.modifier
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Supprimer", width=140, height=38,
            font=self.font_button, fg_color=DANGER,
            hover_color=DANGER_HOVER, command=self.supprimer
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Vider", width=110, height=38,
            font=self.font_button, command=self.vider_formulaire
        ).pack(side="right", padx=4)

        # Tableau
        ctk.CTkLabel(page, text="Liste des patients", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        tf = ctk.CTkFrame(page)
        tf.pack(fill="both", expand=True, padx=self.content_padx, pady=(0, 20))
        self.tree = ttk.Treeview(tf, columns=("id", "name", "age", "phone"), show="headings")
        self.tree.heading("id",    text="ID")
        self.tree.heading("name",  text="Nom")
        self.tree.heading("age",   text="Age")
        self.tree.heading("phone", text="Telephone")
        self.tree.column("id",    width=80,  anchor="center")
        self.tree.column("name",  width=320)
        self.tree.column("age",   width=100, anchor="center")
        self.tree.column("phone", width=240)
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sc.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.remplir_formulaire)

    # ─── PAGE RENDEZ-VOUS ─────────────────────────────────────────
    def _build_page_rendezvous(self):
        page = self.pages["rendezvous"]
        self._filtre_debut = None
        self._filtre_fin = None
        ctk.CTkLabel(page, text="Rendez-vous", font=self.font_title).pack(
            anchor="w", padx=self.content_padx, pady=(12, 4))
        ctk.CTkLabel(page, text="Gestion des rendez-vous",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))

        # Formulaire RDV
        form = ctk.CTkFrame(page)
        form.pack(fill="x", padx=self.content_padx, pady=(0, 6))
        ctk.CTkLabel(form, text="Patient:", font=self.font_label).grid(row=0, column=0, padx=8, pady=8)
        self.rdv_patient_var = ctk.StringVar(value="")
        self.rdv_patient_menu = ctk.CTkOptionMenu(
            form, variable=self.rdv_patient_var, values=[""], width=260,
            height=36, font=self.font_label, dropdown_font=self.font_label
        )
        self.rdv_patient_menu.grid(row=0, column=1, padx=8, pady=8)
        ctk.CTkLabel(form, text="Date:",
                     font=self.font_label).grid(row=0, column=2, padx=8, pady=8)
        self.rdv_date_entry = DateEntry(
            form, date_pattern="yyyy-mm-dd", width=14, font=("Segoe UI", 13),
            background=CAL_BG, foreground="white",
            headersbackground=CAL_BG, headersforeground="white",
            selectbackground=CAL_SELECT, selectforeground="white", borderwidth=2
        )
        self.rdv_date_entry.grid(row=0, column=3, padx=8, pady=8)
        ctk.CTkLabel(form, text="Heure (HH:MM):",
                     font=self.font_label).grid(row=0, column=4, padx=8, pady=8)
        self.rdv_time_entry = ctk.CTkEntry(
            form, placeholder_text="10:00", width=110, height=36, font=self.font_label
        )
        self.rdv_time_entry.grid(row=0, column=5, padx=8, pady=8)
        ctk.CTkLabel(form, text="Description:", font=self.font_label).grid(row=1, column=0, padx=8, pady=8)
        self.rdv_desc_entry = ctk.CTkEntry(
            form, placeholder_text="Motif de la visite", width=520, height=36, font=self.font_label
        )
        self.rdv_desc_entry.grid(row=1, column=1, columnspan=5, padx=8, pady=8, sticky="ew")

        # Boutons RDV
        bf = ctk.CTkFrame(page, fg_color="transparent")
        bf.pack(fill="x", padx=self.content_padx, pady=(0, 6))
        ctk.CTkButton(
            bf, text="Ajouter RDV", width=150, height=38,
            font=self.font_button, command=self.ajouter_rdv
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Modifier RDV", width=150, height=38,
            font=self.font_button, command=self.modifier_rdv
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Supprimer RDV", width=160, height=38,
            font=self.font_button, fg_color=DANGER,
            hover_color=DANGER_HOVER, command=self.supprimer_rdv
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Vider", width=110, height=38,
            font=self.font_button, command=self.vider_rdv
        ).pack(side="right", padx=4)

        # ─── FILTRE PAR DATE + TRI ───────────────────────────────
        ff = ctk.CTkFrame(page, fg_color="transparent")
        ff.pack(fill="x", padx=self.content_padx, pady=(0, 6))
        ctk.CTkLabel(ff, text="Du:", font=self.font_label).pack(side="left", padx=(0, 4))
        self.rdv_filter_debut = DateEntry(
            ff, date_pattern="yyyy-mm-dd", width=14, font=("Segoe UI", 13),
            background=CAL_BG, foreground="white",
            headersbackground=CAL_BG, headersforeground="white",
            selectbackground=CAL_SELECT, selectforeground="white", borderwidth=2
        )
        self.rdv_filter_debut.pack(side="left", padx=4)
        ctk.CTkLabel(ff, text="Au:", font=self.font_label).pack(side="left", padx=(10, 4))
        self.rdv_filter_fin = DateEntry(
            ff, date_pattern="yyyy-mm-dd", width=14, font=("Segoe UI", 13),
            background=CAL_BG, foreground="white",
            headersbackground=CAL_BG, headersforeground="white",
            selectbackground=CAL_SELECT, selectforeground="white", borderwidth=2
        )
        self.rdv_filter_fin.pack(side="left", padx=4)
        ctk.CTkButton(
            ff, text="Filtrer", width=100, height=36, font=self.font_button,
            command=self.filtrer_rendezvous
        ).pack(side="left", padx=8)
        ctk.CTkButton(
            ff, text="Tous", width=80, height=36, font=self.font_button,
            command=self.charger_rendezvous
        ).pack(side="left", padx=4)
        ctk.CTkFrame(ff, width=24, fg_color="transparent").pack(side="left")
        ctk.CTkLabel(ff, text="Trier:", font=self.font_label).pack(side="left", padx=(0, 4))
        self.rdv_sort_var = ctk.StringVar(value="Date ↑")
        ctk.CTkOptionMenu(
            ff, variable=self.rdv_sort_var, width=160, height=36,
            font=self.font_label, dropdown_font=self.font_label,
            values=["Date ↑", "Date ↓", "Patient A→Z", "Patient Z→A"],
            command=lambda _: self._afficher_rdv()
        ).pack(side="left", padx=4)

        # Tableau RDV
        ctk.CTkLabel(page, text="Liste des rendez-vous", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 4))
        tf = ctk.CTkFrame(page)
        tf.pack(fill="both", expand=True, padx=self.content_padx, pady=(0, 20))
        cols = ("id", "patient", "date", "description")
        self.tree_rdv = ttk.Treeview(tf, columns=cols, show="headings")
        self.tree_rdv.heading("id",          text="ID")
        self.tree_rdv.heading("patient",     text="Patient")
        self.tree_rdv.heading("date",        text="Date")
        self.tree_rdv.heading("description", text="Description")
        self.tree_rdv.column("id",          width=70,  anchor="center")
        self.tree_rdv.column("patient",     width=260)
        self.tree_rdv.column("date",        width=200, anchor="center")
        self.tree_rdv.column("description", width=400)
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree_rdv.yview)
        self.tree_rdv.configure(yscrollcommand=sc.set)
        self.tree_rdv.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        self.tree_rdv.bind("<<TreeviewSelect>>", self.remplir_rdv)

    # ─── PAGE NOTES ───────────────────────────────────────────────
    def _build_page_notes(self):
        page = self.pages["notes"]
        ctk.CTkLabel(page, text="Notes", font=self.font_title).pack(
            anchor="w", padx=self.content_padx, pady=(30, 6))
        ctk.CTkLabel(page, text="Notes du medecin",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 14))

        ctk.CTkLabel(page, text="Actions", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        bf = ctk.CTkFrame(page, fg_color="transparent")
        bf.pack(fill="x", padx=self.content_padx, pady=(0, 10))
        ctk.CTkButton(
            bf, text="Actualiser", width=130, height=38,
            font=self.font_button, command=self.charger_notes
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Marquer Lu", width=130, height=38,
            font=self.font_button, command=self.marquer_note_lue
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Supprimer", width=130, height=38,
            font=self.font_button, fg_color=DANGER,
            hover_color=DANGER_HOVER, command=self.supprimer_note_action
        ).pack(side="left", padx=4)

        ctk.CTkLabel(page, text="Liste des notes", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        tf = ctk.CTkFrame(page)
        tf.pack(fill="both", expand=True, padx=self.content_padx, pady=(0, 20))
        cols = ("id", "expediteur", "date", "message", "lu")
        self.tree_notes = ttk.Treeview(tf, columns=cols, show="headings")
        self.tree_notes.heading("id",         text="ID")
        self.tree_notes.heading("expediteur", text="De")
        self.tree_notes.heading("date",       text="Date")
        self.tree_notes.heading("message",    text="Message")
        self.tree_notes.heading("lu",         text="Lu")
        self.tree_notes.column("id",         width=50,  anchor="center")
        self.tree_notes.column("expediteur", width=200)
        self.tree_notes.column("date",       width=180, anchor="center")
        self.tree_notes.column("message",    width=420)
        self.tree_notes.column("lu",         width=70,  anchor="center")
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree_notes.yview)
        self.tree_notes.configure(yscrollcommand=sc.set)
        self.tree_notes.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")

    # ─── LOGIQUE PATIENTS ─────────────────────────────────────────
    charger_patients = charger_patients
    rechercher_patients = rechercher_patients
    remplir_formulaire = remplir_formulaire
    vider_formulaire = vider_formulaire
    ajouter = ajouter
    modifier = modifier
    supprimer = supprimer

    # ─── LOGIQUE RENDEZ-VOUS ─────────────────────────────────────
    rafraichir_menu_patients = rafraichir_menu_patients
    _appliquer_tri = _appliquer_tri
    _afficher_rdv = _afficher_rdv
    charger_rendezvous = charger_rendezvous
    filtrer_rendezvous = filtrer_rendezvous
    remplir_rdv = remplir_rdv
    vider_rdv = vider_rdv
    _get_patient_id_selectionne = _get_patient_id_selectionne
    ajouter_rdv = ajouter_rdv
    modifier_rdv = modifier_rdv
    supprimer_rdv = supprimer_rdv

    # ─── LOGIQUE NOTES ────────────────────────────────────────────
    charger_notes = charger_notes
    _get_note_selectionnee = _get_note_selectionnee
    marquer_note_lue = marquer_note_lue
    supprimer_note_action = supprimer_note_action


# EOF

