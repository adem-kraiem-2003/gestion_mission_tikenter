import re
from models.rendezvous import get_all_rendezvous, ajouter_rendezvous, modifier_rendezvous, supprimer_rendezvous, get_patients_liste
from datetime import datetime
from tkinter import messagebox


def _valider_rdv(patient_id, heure, description):
    """Valide les champs du formulaire RDV. Retourne (ok, message)."""
    if patient_id is None:
        return False, "Veuillez sélectionner un patient."
    heure = heure.strip()
    if not heure:
        return False, "L'heure est obligatoire."
    if not re.fullmatch(r"([01]?[0-9]|2[0-3]):[0-5][0-9]", heure):
        return False, "Format d'heure invalide. Utilisez HH:MM (ex: 09:30)."
    if not description.strip():
        return False, "La description est obligatoire."
    if len(description.strip()) < 3:
        return False, "La description doit contenir au moins 3 caractères."
    return True, ""


def rafraichir_menu_patients(self):
    """Actualise la liste des patients dans le menu déroulant RDV"""
    self.patients_liste = get_patients_liste()
    noms = [str(p["id"]) + " - " + p["name"] for p in self.patients_liste]
    self.rdv_patient_menu.configure(values=noms if noms else [""])
    if noms:
        self.rdv_patient_var.set(noms[0])


def _appliquer_tri(self, rdv_list):
    """Applique le tri choisi sur la liste des rendez-vous"""
    tri = self.rdv_sort_var.get()
    if tri == "Date ↓":
        return sorted(rdv_list, key=lambda r: str(r["date_rdv"]), reverse=True)
    elif tri == "Patient A→Z":
        return sorted(rdv_list, key=lambda r: str(r["patient_name"]).lower())
    elif tri == "Patient Z→A":
        return sorted(rdv_list, key=lambda r: str(r["patient_name"]).lower(), reverse=True)
    return sorted(rdv_list, key=lambda r: str(r["date_rdv"]))  # Date ↑ par défaut


def _afficher_rdv(self):
    """Applique filtre actif + tri, puis affiche les rendez-vous"""
    rdv = get_all_rendezvous()
    if self._filtre_debut:
        rdv = [r for r in rdv if str(r["date_rdv"])[:10] >= self._filtre_debut]
    if self._filtre_fin:
        rdv = [r for r in rdv if str(r["date_rdv"])[:10] <= self._filtre_fin]
    for row in self.tree_rdv.get_children():
        self.tree_rdv.delete(row)
    for r in self._appliquer_tri(rdv):
        self.tree_rdv.insert("", "end", values=(
            r["id"], r["patient_name"], r["date_rdv"], r["description"]
        ))


def charger_rendezvous(self):
    """Charge tous les rendez-vous"""
    self.rafraichir_menu_patients()
    self._filtre_debut = None
    self._filtre_fin = None
    self._afficher_rdv()


def filtrer_rendezvous(self):
    """Filtre les rendez-vous par plage de dates"""
    self._filtre_debut = self.rdv_filter_debut.get().strip() or None
    self._filtre_fin = self.rdv_filter_fin.get().strip() or None
    self._afficher_rdv()


def remplir_rdv(self, event=None):
    """Remplit le formulaire RDV avec les données du RDV sélectionné"""
    selection = self.tree_rdv.selection()
    if not selection:
        return
    valeurs = self.tree_rdv.item(selection[0], "values")
    self.vider_rdv()
    self.selected_rdv_id = int(valeurs[0])
    # Retrouver patient dans le menu
    for i, p in enumerate(self.patients_liste):
        if p["name"] == valeurs[1]:
            self.rdv_patient_var.set(str(p["id"]) + " - " + p["name"])
            break
    dt_str = str(valeurs[2])
    try:
        self.rdv_date_entry.set_date(datetime.strptime(dt_str[:10], "%Y-%m-%d").date())
    except Exception:
        pass
    self.rdv_time_entry.delete(0, "end")
    self.rdv_time_entry.insert(0, dt_str[11:16] if len(dt_str) > 10 else "")
    self.rdv_desc_entry.insert(0, str(valeurs[3]))


def vider_rdv(self):
    """Vide le formulaire RDV et désélectionne"""
    self.rdv_date_entry.set_date(datetime.today())
    self.rdv_time_entry.delete(0, "end")
    self.rdv_desc_entry.delete(0, "end")
    self.selected_rdv_id = None
    self.tree_rdv.selection_remove(self.tree_rdv.selection())


def _get_patient_id_selectionne(self):
    """Récupère l'ID du patient sélectionné dans le menu RDV"""
    valeur = self.rdv_patient_var.get()
    if not valeur or " - " not in valeur:
        return None
    try:
        return int(valeur.split(" - ")[0])
    except ValueError:
        return None


def ajouter_rdv(self):
    """Ajoute un nouveau rendez-vous"""
    patient_id = self._get_patient_id_selectionne()
    ok_val, msg_val = _valider_rdv(patient_id, self.rdv_time_entry.get(), self.rdv_desc_entry.get())
    if not ok_val:
        messagebox.showwarning("Saisie invalide", msg_val)
        return
    ok, msg = ajouter_rendezvous(patient_id, f"{self.rdv_date_entry.get()} {self.rdv_time_entry.get()}", self.rdv_desc_entry.get())
    if ok:
        messagebox.showinfo("Succes", msg)
        self.vider_rdv()
        self.charger_rendezvous()
    else:
        messagebox.showerror("Erreur", msg)


def modifier_rdv(self):
    """Modifie le rendez-vous sélectionné"""
    if not self.selected_rdv_id:
        messagebox.showwarning("Attention", "Selectionnez un rendez-vous dans le tableau.")
        return
    patient_id = self._get_patient_id_selectionne()
    ok_val, msg_val = _valider_rdv(patient_id, self.rdv_time_entry.get(), self.rdv_desc_entry.get())
    if not ok_val:
        messagebox.showwarning("Saisie invalide", msg_val)
        return
    ok, msg = modifier_rendezvous(self.selected_rdv_id, patient_id, f"{self.rdv_date_entry.get()} {self.rdv_time_entry.get()}", self.rdv_desc_entry.get())
    if ok:
        messagebox.showinfo("Succes", msg)
        self.vider_rdv()
        self.charger_rendezvous()
    else:
        messagebox.showerror("Erreur", msg)


def supprimer_rdv(self):
    """Supprime le rendez-vous sélectionné"""
    if not self.selected_rdv_id:
        messagebox.showwarning("Attention", "Selectionnez un rendez-vous dans le tableau.")
        return
    if messagebox.askyesno("Confirmation", "Supprimer ce rendez-vous ?"):
        ok, msg = supprimer_rendezvous(self.selected_rdv_id)
        if ok:
            messagebox.showinfo("Succes", msg)
            self.vider_rdv()
            self.charger_rendezvous()
        else:
            messagebox.showerror("Erreur", msg)
