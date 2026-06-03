from models.patient import get_all_patients, chercher_patients, get_patient_notes, modifier_notes_patient
from models.rendezvous import get_all_rendezvous
from tkinter import messagebox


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


def afficher_fiche_patient(self, event=None):
    """Affiche la fiche détaillée du patient sélectionné"""
    selection = self.tree.selection()
    if not selection:
        return

    valeurs = self.tree.item(selection[0], "values")
    patient_id = int(valeurs[0])
    self.selected_patient_id = patient_id

    # Mettre à jour les champs de la fiche
    self.fiche_labels["id"].configure(text=str(valeurs[0]))
    self.fiche_labels["name"].configure(text=str(valeurs[1]))
    self.fiche_labels["age"].configure(text=str(valeurs[2]))
    self.fiche_labels["phone"].configure(text=str(valeurs[3]))

    # Récupérer et afficher les rendez-vous et notes du patient
    self._afficher_rdv_patient(patient_id)
    self._afficher_notes_patient(patient_id)


def _afficher_rdv_patient(self, patient_id):
    """Affiche les rendez-vous d'un patient"""
    rdv_list = get_all_rendezvous()
    patient_rdv = [r for r in rdv_list if r["patient_id"] == patient_id]

    self.fiche_rdv_text.configure(state="normal")
    self.fiche_rdv_text.delete("1.0", "end")

    if not patient_rdv:
        self.fiche_rdv_text.insert("1.0", "❌ Aucun rendez-vous")
    else:
        patient_rdv.sort(key=lambda x: x["date_rdv"], reverse=True)
        contenu = ""
        for r in patient_rdv:
            date_str = str(r["date_rdv"])[:16]
            contenu += f"📅 {date_str}\n"
            if r["description"]:
                contenu += f"   {r['description']}\n"
            contenu += "\n"
        self.fiche_rdv_text.insert("1.0", contenu)

    self.fiche_rdv_text.configure(state="disabled")


def _afficher_notes_patient(self, patient_id):
    """Affiche les notes du patient"""
    notes = get_patient_notes(patient_id)
    self.fiche_notes_text.configure(state="normal")
    self.fiche_notes_text.delete("1.0", "end")
    self.fiche_notes_text.insert("1.0", notes)
    self.fiche_notes_text.configure(state="normal")


def sauvegarder_notes_patient(self):
    """Sauvegarde les notes du patient"""
    if not self.selected_patient_id:
        messagebox.showwarning("Attention", "Selectionnez un patient d'abord.")
        return

    notes = self.fiche_notes_text.get("1.0", "end").strip()
    ok, msg = modifier_notes_patient(self.selected_patient_id, notes)

    if ok:
        messagebox.showinfo("Succes", msg)
    else:
        messagebox.showerror("Erreur", msg)
