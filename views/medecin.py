import customtkinter as ctk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry

from models.patient import get_all_patients, chercher_patients, get_patient_notes, modifier_notes_patient
from models.rendezvous import get_all_rendezvous
from models.notes import envoyer_note, get_notes
from theme import (SIDEBAR_BG, SIDEBAR_HOVER, SIDEBAR_ACTIVE, SIDEBAR_BORDER,
                   SIDEBAR_TEXT, SIDEBAR_TEXT_ROLE, SIDEBAR_TEXT_EMAIL,
                   SIDEBAR_NAV_INACTIVE, SIDEBAR_DECON_TEXT, SIDEBAR_DECON_HOVER,
                   BG_PANEL, BG_PANEL_HEADER, BG_INFO_FRAME, BG_TEXTBOX,
                   PRIMARY, PRIMARY_HOVER, PRIMARY_LIGHT,
                   TEXT_PRIMARY, TEXT_SECONDARY, TEXT_MUTED,
                   ACCENT_ID, ACCENT_NAME, ACCENT_AGE, ACCENT_PHONE,
                   BORDER, CAL_BG, CAL_SELECT)

# Import des modules de styles et logique
from views.shared.styles import apply_treeview_style
from views.medecin_logic.patients import (
    charger_patients, rechercher_patients, afficher_fiche_patient,
    _afficher_rdv_patient, _afficher_notes_patient, sauvegarder_notes_patient
)
from views.medecin_logic.rendezvous import (
    _appliquer_tri, _afficher_rdv, charger_rendezvous, filtrer_rendezvous
)
from views.medecin_logic.notes import (
    envoyer_note_action, charger_notes_envoyes
)


class MedecinView(ctk.CTkToplevel):
    def __init__(self, master, user):
        super().__init__(master)
        self.user = user
        self.title("Gestion Clinique - Medecin")
        self.geometry("1100x660")
        self.font_title = ctk.CTkFont(size=28, weight="bold")
        self.font_section = ctk.CTkFont(size=16, weight="bold")
        self.font_label = ctk.CTkFont(size=14)
        self.font_button = ctk.CTkFont(size=14, weight="bold")
        self.font_sidebar_title = ctk.CTkFont(size=24, weight="bold")
        self.font_sidebar = ctk.CTkFont(size=14)
        self.font_sidebar_small = ctk.CTkFont(size=12)
        self.content_padx = 32
        self._build_ui()
        self.charger_patients()
        self.charger_rendezvous()
        self.charger_notes_envoyes()
        self.afficher_page("patients")

    # ─── STRUCTURE PRINCIPALE ─────────────────────────────────────
    def _build_ui(self):
        self.sidebar = ctk.CTkFrame(self, width=210, corner_radius=0,
                                     fg_color=SIDEBAR_BG, border_color=SIDEBAR_BORDER, border_width=1)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.pack(side="left", fill="both", expand=True)

        self._apply_treeview_style()
        self._build_sidebar()
        self._build_pages()

    def _apply_treeview_style(self):
        apply_treeview_style(self)

    def _build_sidebar(self):
        ctk.CTkLabel(
            self.sidebar, text="Clinique",
            font=self.font_sidebar_title, text_color=SIDEBAR_TEXT
        ).pack(pady=(28, 4), padx=16)
        ctk.CTkLabel(
            self.sidebar, text="Medecin",
            font=self.font_sidebar, text_color=SIDEBAR_TEXT_ROLE
        ).pack(pady=(0, 4))
        ctk.CTkLabel(
            self.sidebar, text=self.user["email"],
            font=self.font_sidebar_small, text_color=SIDEBAR_TEXT_EMAIL, wraplength=180
        ).pack(pady=(0, 20))

        ctk.CTkFrame(self.sidebar, height=1, fg_color=SIDEBAR_BORDER).pack(fill="x", padx=16, pady=(0, 14))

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
        ctk.CTkLabel(page, text="Consultation et suivi medical",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 14))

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

        # Conteneur principal avec tableau + fiche
        main_container = ctk.CTkFrame(page, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=self.content_padx, pady=(0, 20))

        # ─── COLONNE GAUCHE : TABLEAU ───────────────────────────
        left_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 14))

        ctk.CTkLabel(left_frame, text="Liste des patients", font=self.font_section).pack(
            anchor="w", pady=(0, 6))

        tf = ctk.CTkFrame(left_frame)
        tf.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tf, columns=("id", "name", "age", "phone"), show="headings")
        self.tree.heading("id",    text="ID")
        self.tree.heading("name",  text="Nom")
        self.tree.heading("age",   text="Age")
        self.tree.heading("phone", text="Telephone")
        self.tree.column("id",    width=50,  anchor="center")
        self.tree.column("name",  width=200)
        self.tree.column("age",   width=60,  anchor="center")
        self.tree.column("phone", width=140)
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sc.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")
        self.tree.bind("<<TreeviewSelect>>", self.afficher_fiche_patient)

        # ─── COLONNE DROITE : FICHE PATIENT ─────────────────────
        right_frame = ctk.CTkFrame(main_container, fg_color=BG_PANEL, corner_radius=12,
                                    border_color=BORDER, border_width=1)
        right_frame.pack(side="right", fill="both", padx=0)
        right_frame.pack_propagate(False)
        right_frame.configure(width=360)

        # En-tête fiche
        header = ctk.CTkFrame(right_frame, fg_color=BG_PANEL_HEADER, corner_radius=8)
        header.pack(fill="x", padx=14, pady=12)
        ctk.CTkLabel(
            header, text="\U0001f464 FICHE PATIENT", 
            font=ctk.CTkFont(size=16, weight="bold"), text_color=TEXT_PRIMARY
        ).pack(anchor="w", padx=12, pady=10)

        # Conteneur scrollable pour la fiche
        fiche_scroll_frame = ctk.CTkScrollableFrame(right_frame, fg_color="transparent")
        fiche_scroll_frame.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.fiche_labels = {}

        # ─── INFORMATIONS PATIENT ───────────────────────────────
        ctk.CTkLabel(
            fiche_scroll_frame, text="Informations Générales", 
            font=ctk.CTkFont(size=13, weight="bold"), text_color=PRIMARY
        ).pack(anchor="w", pady=(0, 8))

        info_frame = ctk.CTkFrame(fiche_scroll_frame, fg_color=BG_INFO_FRAME, corner_radius=8,
                                  border_color=BORDER, border_width=1)
        info_frame.pack(fill="x", pady=(0, 12))

        fiche_fields = [
            ("id", "ID Clinique", "#3b82f6"),
            ("name", "Nom Complet", "#10b981"),
            ("age", "Âge", "#f59e0b"),
            ("phone", "Téléphone", "#ec4899"),
        ]

        for key, label, color in fiche_fields:
            sub_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            sub_frame.pack(fill="x", padx=12, pady=8)

            ctk.CTkLabel(
                sub_frame, text=f"◆ {label}", 
                font=ctk.CTkFont(size=12, weight="bold"), text_color=color
            ).pack(anchor="w", pady=(0, 3))

            value_label = ctk.CTkLabel(
                sub_frame, text="—",
                font=ctk.CTkFont(size=13), text_color=TEXT_PRIMARY
            )
            value_label.pack(anchor="w", padx=(16, 0))
            self.fiche_labels[key] = value_label

        # ─── RENDEZ-VOUS ────────────────────────────────────────
        ctk.CTkLabel(
            fiche_scroll_frame, text="📅 Rendez-vous", 
            font=ctk.CTkFont(size=13, weight="bold"), text_color=ACCENT_NAME
        ).pack(anchor="w", pady=(14, 8))

        self.fiche_rdv_text = ctk.CTkTextbox(
            fiche_scroll_frame, height=90, corner_radius=8, fg_color=BG_TEXTBOX, 
            font=ctk.CTkFont(size=11), text_color=TEXT_SECONDARY
        )
        self.fiche_rdv_text.pack(fill="both", expand=False, padx=0, pady=(0, 12))
        self.fiche_rdv_text.configure(state="disabled")

        # ─── NOTES MÉDICALES ────────────────────────────────────
        ctk.CTkLabel(
            fiche_scroll_frame, text="📝 Notes Médicales", 
            font=ctk.CTkFont(size=13, weight="bold"), text_color=ACCENT_AGE
        ).pack(anchor="w", pady=(0, 8))

        ctk.CTkLabel(
            fiche_scroll_frame, text="Observations et suivi du m\u00e9decin", 
            font=ctk.CTkFont(size=10), text_color=TEXT_MUTED
        ).pack(anchor="w", pady=(0, 6))

        self.fiche_notes_text = ctk.CTkTextbox(
            fiche_scroll_frame, height=120, corner_radius=8, fg_color=BG_TEXTBOX,
            font=ctk.CTkFont(size=11), text_color=TEXT_PRIMARY
        )
        self.fiche_notes_text.pack(fill="both", expand=False, padx=0, pady=(0, 10))

        # Bouton sauvegarder
        ctk.CTkButton(
            fiche_scroll_frame, text="💾 Sauvegarder les notes", 
            height=38, font=self.font_button,
            fg_color=PRIMARY, hover_color=PRIMARY_HOVER, corner_radius=8,
            command=self.sauvegarder_notes_patient
        ).pack(fill="x", pady=(0, 12))

        self.selected_patient_id = None

    # ─── PAGE RENDEZ-VOUS (lecture seule) ─────────────────────────
    def _build_page_rendezvous(self):
        page = self.pages["rendezvous"]
        self._filtre_debut = None
        self._filtre_fin = None
        ctk.CTkLabel(page, text="Rendez-vous", font=self.font_title).pack(
            anchor="w", padx=self.content_padx, pady=(30, 6))
        ctk.CTkLabel(page, text="Lecture seule",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 14))

        # ─── FILTRE PAR DATE ────────────────────────────────────
        ctk.CTkLabel(page, text="Filtrer par date", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        ff = ctk.CTkFrame(page, fg_color="transparent")
        ff.pack(fill="x", padx=self.content_padx, pady=(0, 14))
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

        ctk.CTkLabel(page, text="Liste des rendez-vous", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))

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
        self.tree_rdv.column("description", width=430)
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree_rdv.yview)
        self.tree_rdv.configure(yscrollcommand=sc.set)
        self.tree_rdv.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")

    # ─── PAGE NOTES (envoyer une note) ────────────────────────────
    def _build_page_notes(self):
        page = self.pages["notes"]
        ctk.CTkLabel(page, text="Notes", font=self.font_title).pack(
            anchor="w", padx=self.content_padx, pady=(30, 6))
        ctk.CTkLabel(page, text="Envoyer une note a la Secretaire",
                     font=self.font_label, text_color=TEXT_MUTED).pack(
            anchor="w", padx=self.content_padx, pady=(0, 12))

        ctk.CTkLabel(page, text="Message", font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))
        self.note_textbox = ctk.CTkTextbox(
            page, height=160, corner_radius=10, font=self.font_label
        )
        self.note_textbox.pack(fill="x", padx=self.content_padx, pady=(0, 10))

        bf = ctk.CTkFrame(page, fg_color="transparent")
        bf.pack(fill="x", padx=self.content_padx, pady=(0, 20))
        ctk.CTkButton(
            bf, text="Envoyer", width=130, height=40,
            font=self.font_button, command=self.envoyer_note_action
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Effacer", width=120, height=40,
            font=self.font_button,
            command=lambda: self.note_textbox.delete("1.0", "end")
        ).pack(side="left", padx=4)
        ctk.CTkButton(
            bf, text="Actualiser", width=120, height=40,
            font=self.font_button, command=self.charger_notes_envoyes
        ).pack(side="right", padx=4)

        ctk.CTkLabel(page, text="Historique des notes envoyees",
                     font=self.font_section).pack(
            anchor="w", padx=self.content_padx, pady=(0, 6))

        tf = ctk.CTkFrame(page)
        tf.pack(fill="both", expand=True, padx=self.content_padx, pady=(0, 20))
        cols = ("id", "date", "message", "lu")
        self.tree_notes = ttk.Treeview(tf, columns=cols, show="headings")
        self.tree_notes.heading("id",      text="ID")
        self.tree_notes.heading("date",    text="Date")
        self.tree_notes.heading("message", text="Message")
        self.tree_notes.heading("lu",      text="Lu")
        self.tree_notes.column("id",      width=50,  anchor="center")
        self.tree_notes.column("date",    width=180, anchor="center")
        self.tree_notes.column("message", width=520)
        self.tree_notes.column("lu",      width=70,  anchor="center")
        sc = ttk.Scrollbar(tf, orient="vertical", command=self.tree_notes.yview)
        self.tree_notes.configure(yscrollcommand=sc.set)
        self.tree_notes.pack(side="left", fill="both", expand=True)
        sc.pack(side="right", fill="y")

    # ─── LOGIQUE ──────────────────────────────────────────────────
    # ─── LOGIQUE PATIENTS ─────────────────────────────────────────
    charger_patients = charger_patients
    rechercher_patients = rechercher_patients
    afficher_fiche_patient = afficher_fiche_patient
    _afficher_rdv_patient = _afficher_rdv_patient
    _afficher_notes_patient = _afficher_notes_patient
    sauvegarder_notes_patient = sauvegarder_notes_patient

    # ─── LOGIQUE RENDEZ-VOUS ─────────────────────────────────────
    _appliquer_tri = _appliquer_tri
    _afficher_rdv = _afficher_rdv
    charger_rendezvous = charger_rendezvous
    filtrer_rendezvous = filtrer_rendezvous

    # ─── LOGIQUE NOTES ────────────────────────────────────────────
    envoyer_note_action = envoyer_note_action
    charger_notes_envoyes = charger_notes_envoyes


# EOF


