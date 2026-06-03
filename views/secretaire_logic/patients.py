import re
from models.patient import get_all_patients, chercher_patients


def _valider_patient(nom, age, tel):
    """Valide les champs du formulaire patient. Retourne (ok, message)."""
    nom = nom.strip()
    age = age.strip()
    tel = tel.strip()

    if not nom:
        return False, "Le nom est obligatoire."
    if len(nom) < 2:
        return False, "Le nom doit contenir au moins 2 caractères."
    if not re.fullmatch(r"[A-Za-zÀ-ÿ\s\-']+", nom):
        return False, "Le nom ne doit contenir que des lettres."
    if not age:
        return False, "L'age est obligatoire."
    if not age.isdigit():
        return False, "L'age doit être un nombre entier."
    if not (0 <= int(age) <= 130):
        return False, "L'age doit être compris entre 0 et 130."
    if not tel:
        return False, "Le téléphone est obligatoire."
    if not re.fullmatch(r"[0-9+\s\-]{6,20}", tel):
        return False, "Le téléphone doit contenir uniquement des chiffres (6-20 caractères)."
    return True, ""


def charger_patients(self):
    """Charge tous les patients dans le tableau"""
    for row in self.tree.get_children():
        self.tree.delete(row)
    for p in get_all_patients():
        self.tree.insert("", "end", values=(p["id"], p["name"], p["age"], p["phone"]))


def rechercher_patients(self, event=None):
    """Recherche les patients par nom (en temps réel)"""
    keyword = self.search_entry.get().strip()
    for row in self.tree.get_children():
        self.tree.delete(row)
    for p in chercher_patients(keyword):
        self.tree.insert("", "end", values=(p["id"], p["name"], p["age"], p["phone"]))


def remplir_formulaire(self, event):
    """Remplit le formulaire avec les données du patient sélectionné"""
    selection = self.tree.selection()
    if not selection:
        return
    valeurs = self.tree.item(selection[0], "values")
    self.vider_formulaire()
    self.nom_entry.insert(0, valeurs[1])
    self.age_entry.insert(0, valeurs[2])
    self.tel_entry.insert(0, valeurs[3])
    self.selected_id = int(valeurs[0])


def vider_formulaire(self):
    """Vide le formulaire et désélectionne le patient"""
    self.nom_entry.delete(0, "end")
    self.age_entry.delete(0, "end")
    self.tel_entry.delete(0, "end")
    self.selected_id = None
    self.tree.selection_remove(self.tree.selection())


def ajouter(self):
    """Ajoute un nouveau patient"""
    from tkinter import messagebox
    from models.patient import ajouter_patient

    ok_val, msg_val = _valider_patient(self.nom_entry.get(), self.age_entry.get(), self.tel_entry.get())
    if not ok_val:
        messagebox.showwarning("Saisie invalide", msg_val)
        return
    ok, msg = ajouter_patient(self.nom_entry.get(), self.age_entry.get(), self.tel_entry.get())
    if ok:
        messagebox.showinfo("Succes", msg)
        self.vider_formulaire()
        self.charger_patients()
        self.rafraichir_menu_patients()
    else:
        messagebox.showerror("Erreur", msg)


def modifier(self):
    """Modifie le patient sélectionné"""
    from tkinter import messagebox
    from models.patient import modifier_patient

    if not self.selected_id:
        messagebox.showwarning("Attention", "Selectionnez un patient dans le tableau.")
        return
    ok_val, msg_val = _valider_patient(self.nom_entry.get(), self.age_entry.get(), self.tel_entry.get())
    if not ok_val:
        messagebox.showwarning("Saisie invalide", msg_val)
        return
    ok, msg = modifier_patient(self.selected_id, self.nom_entry.get(), self.age_entry.get(), self.tel_entry.get())
    if ok:
        messagebox.showinfo("Succes", msg)
        self.vider_formulaire()
        self.charger_patients()
        self.rafraichir_menu_patients()
    else:
        messagebox.showerror("Erreur", msg)


def supprimer(self):
    """Supprime le patient sélectionné"""
    from tkinter import messagebox
    from models.patient import supprimer_patient
    
    if not self.selected_id:
        messagebox.showwarning("Attention", "Selectionnez un patient dans le tableau.")
        return
    if messagebox.askyesno("Confirmation", "Supprimer ce patient ?"):
        ok, msg = supprimer_patient(self.selected_id)
        if ok:
            messagebox.showinfo("Succes", msg)
            self.vider_formulaire()
            self.charger_patients()
            self.rafraichir_menu_patients()
        else:
            messagebox.showerror("Erreur", msg)
