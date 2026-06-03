import customtkinter as ctk
from tkinter import messagebox

from auth.login import authenticate_user
from views.medecin import MedecinView
from views.secretaire import SecretaireView

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")


class LoginApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gestion Clinique - Connexion")
        self.geometry("400x260")
        self.resizable(False, False)
        self.configure(fg_color="#f0f4f8")
        self.role_window = None
        self._build_ui()

    def _build_ui(self):
        frame = ctk.CTkFrame(self, fg_color="#ffffff", corner_radius=12,
                              border_color="#e2e8f0", border_width=1)
        frame.pack(fill="both", expand=True, padx=40, pady=40)

        ctk.CTkLabel(frame, text="Connexion", font=ctk.CTkFont(size=22, weight="bold"),
                     text_color="#1e293b").pack(pady=(10, 14))

        self.email_entry = ctk.CTkEntry(frame, placeholder_text="Email", width=280)
        self.email_entry.pack(pady=6)

        self.password_entry = ctk.CTkEntry(frame, placeholder_text="Mot de passe", show="*", width=280)
        self.password_entry.pack(pady=6)

        ctk.CTkButton(frame, text="Se connecter", width=280, command=self.login,
                      fg_color="#2563eb", hover_color="#1d4ed8",
                      text_color="#ffffff").pack(pady=10)

    def login(self):
        email = self.email_entry.get()
        password = self.password_entry.get()

        success, message, user = authenticate_user(email, password)

        if not success:
            messagebox.showerror("Erreur", message)
            return

        role = user["role"]

        if role == "medecin":
            self.role_window = MedecinView(self, user)
        elif role == "secretaire":
            self.role_window = SecretaireView(self, user)
        else:
            messagebox.showerror("Erreur", "Role non reconnu.")
            return

        self.withdraw()
        self.role_window.protocol("WM_DELETE_WINDOW", self.retour_login)

    def retour_login(self):
        if self.role_window:
            self.role_window.destroy()
            self.role_window = None
        self.deiconify()


if __name__ == "__main__":
    
    app = LoginApp()
    app.mainloop()
