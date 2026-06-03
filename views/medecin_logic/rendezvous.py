from models.rendezvous import get_all_rendezvous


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
    self._filtre_debut = None
    self._filtre_fin = None
    self._afficher_rdv()


def filtrer_rendezvous(self):
    """Filtre les rendez-vous par plage de dates"""
    self._filtre_debut = self.rdv_filter_debut.get().strip() or None
    self._filtre_fin = self.rdv_filter_fin.get().strip() or None
    self._afficher_rdv()
