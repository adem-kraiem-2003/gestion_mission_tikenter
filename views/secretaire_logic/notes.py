from models.notes import get_notes, marquer_lu, supprimer_note
from tkinter import messagebox


def charger_notes(self):
    """Charge toutes les notes reçues"""
    for row in self.tree_notes.get_children():
        self.tree_notes.delete(row)
    for n in get_notes():
        lu_label = "Oui" if n["lu"] else "Non"
        tag = "lu" if n["lu"] else "nouveau"
        self.tree_notes.insert("", "end", values=(
            n["id"], n["expediteur"], str(n["date_envoi"]), n["message"], lu_label
        ), tags=(tag,))
    self.tree_notes.tag_configure("nouveau", background="#fff3cd")
    self.tree_notes.tag_configure("lu", background="")


def _get_note_selectionnee(self):
    """Récupère l'ID de la note sélectionnée"""
    selection = self.tree_notes.selection()
    if not selection:
        return None
    return int(self.tree_notes.item(selection[0], "values")[0])


def marquer_note_lue(self):
    """Marque la note sélectionnée comme lue"""
    note_id = self._get_note_selectionnee()
    if note_id is None:
        messagebox.showwarning("Attention", "Selectionnez une note dans le tableau.")
        return
    marquer_lu(note_id)
    self.charger_notes()


def supprimer_note_action(self):
    """Supprime la note sélectionnée"""
    note_id = self._get_note_selectionnee()
    if note_id is None:
        messagebox.showwarning("Attention", "Selectionnez une note dans le tableau.")
        return
    if messagebox.askyesno("Confirmation", "Supprimer cette note ?"):
        ok, msg = supprimer_note(note_id)
        if ok:
            self.charger_notes()
        else:
            messagebox.showerror("Erreur", msg)
