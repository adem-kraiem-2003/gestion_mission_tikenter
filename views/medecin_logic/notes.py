from models.notes import envoyer_note, get_notes
from tkinter import messagebox


def envoyer_note_action(self):
    """Envoie une note à la secrétaire"""
    message = self.note_textbox.get("1.0", "end").strip()
    if not message:
        messagebox.showwarning("Saisie invalide", "Le message ne peut pas être vide.")
        return
    if len(message) < 5:
        messagebox.showwarning("Saisie invalide", "Le message doit contenir au moins 5 caractères.")
        return
    ok, msg = envoyer_note(self.user["email"], message)
    if ok:
        messagebox.showinfo("Succes", msg)
        self.note_textbox.delete("1.0", "end")
        self.charger_notes_envoyes()
    else:
        messagebox.showerror("Erreur", msg)


def charger_notes_envoyes(self):
    """Charge l'historique des notes envoyées"""
    for row in self.tree_notes.get_children():
        self.tree_notes.delete(row)
    for n in get_notes():
        lu_label = "Oui" if n["lu"] else "Non"
        self.tree_notes.insert("", "end", values=(
            n["id"], str(n["date_envoi"]), n["message"], lu_label
        ))
