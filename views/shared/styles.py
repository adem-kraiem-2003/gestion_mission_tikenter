from tkinter import ttk
from theme import TEXT_PRIMARY, PRIMARY_LIGHT


def apply_treeview_style(self):
    """Configure le style du Treeview (light mode)"""
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",
        rowheight=34, font=("Segoe UI", 13),
        background="#ffffff", foreground=TEXT_PRIMARY,
        fieldbackground="#ffffff", borderwidth=0
    )
    style.configure("Treeview.Heading",
        font=("Segoe UI", 14, "bold"),
        background="#f0f4f8", foreground=TEXT_PRIMARY,
        relief="flat"
    )
    style.map("Treeview",
        background=[("selected", PRIMARY_LIGHT)],
        foreground=[("selected", TEXT_PRIMARY)]
    )
    style.map("Treeview.Heading",
        background=[("active", "#e2e8f0")]
    )
