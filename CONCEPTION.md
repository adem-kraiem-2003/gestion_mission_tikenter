# 📋 Conception - Gestion de Clinique

## 🎯 Fonctionnalités Actuelles

### 1. **Authentification**
- Login par email + password
- Redirection selon le rôle (médecin / secrétaire)

### 2. **Interface Médecin** (READ-ONLY)
- Voir la liste des patients
- Voir les détails (nom, age, téléphone)
- **Impossible de modifier/supprimer**

### 3. **Interface Secrétaire** (CRUD complet)
- ✅ Ajouter un patient
- ✅ Voir la liste des patients
- ✅ Modifier un patient (clic sur ligne → formulaire remplit)
- ✅ Supprimer un patient (confirmation)

---

## 🚀 Nouvelles Fonctionnalités Possibles

### **Niveau 1 - FACILE** (1-2 jours)

#### 1.1 Gestion des Rendez-vous
**Cas d'utilisation:**
- Secrétaire: ajouter/modifier/supprimer rendez-vous
- Médecin: voir rendez-vous du jour
- Afficher tableau: `Patient | Date | Heure | Description`

**Pourquoi:** Essentiel pour une clinique

#### 1.2 Recherche de Patients
**Cas d'utilisation:**
- Barre de recherche par nom
- Filtre en temps réel
- Affiche: Jean D*, Jean Dupont...

**Code simple:**
```python
def chercher_patients(keyword):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM patients WHERE name LIKE %s", (f"%{keyword}%",))
    return cursor.fetchall()
```

#### 1.3 Export en CSV
**Cas d'utilisation:**
- Bouton "Exporter" → patients.csv
- Utile pour rapports/sauvegarde

**Code simple:**
```python
import csv
def exporter_patients(filename="patients.csv"):
    patients = get_all_patients()
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'name', 'age', 'phone'])
        writer.writeheader()
        writer.writerows(patients)
```

---

### **Niveau 2 - MOYEN** (3-5 jours)

#### 2.1 Gestion des Rendez-vous Complets
- Voir agenda du médecin
- Conflits détectés automatiquement
- Notifications (patient pas venu?)

#### 2.2 Historique Médical
**Nouvelle table:**
```sql
CREATE TABLE consultations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT,
    medecin_id INT,
    date_consultation DATETIME,
    diagnostic TEXT,
    prescription TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id)
);
```

#### 2.3 Dashboard/Statistiques
**Afficher:**
- Nombre total de patients
- Rendez-vous du jour
- Patients les plus récents
- Graphique rendez-vous par jour

---

### **Niveau 3 - AVANCÉ** (1-2 semaines)

#### 3.1 Gestion Factures/Paiements
- Ajouter coût d'une consultation
- Générer facture PDF
- Suivi des paiements

#### 3.2 Notifications Email
- Rappel rendez-vous 24h avant
- Confirmation de prise RDV

#### 3.3 Gestion des Utilisateurs
- Interface admin pour ajouter médecin/secrétaire
- Réinitialiser mot de passe
- Historique connexions

#### 3.4 Sécurité Avancée
- Chiffrement des mots de passe (bcrypt)
- Logs des actions (qui a modifié quoi?)
- 2FA (authentification 2 facteurs)

---

## 📊 Tableau - Priorité vs Difficulté

| Fonctionnalité | Priorité | Difficulté | Temps |
|---|---|---|---|
| Gestion RDV | ⭐⭐⭐ | ⭐ | 1-2j |
| Recherche patients | ⭐⭐⭐ | ⭐ | 2h |
| Export CSV | ⭐⭐ | ⭐ | 2h |
| Dashboard | ⭐⭐⭐ | ⭐⭐ | 1j |
| Historique médical | ⭐⭐ | ⭐⭐ | 2j |
| Factures | ⭐ | ⭐⭐⭐ | 3j |
| Notifications Email | ⭐⭐ | ⭐⭐ | 2j |
| Gestion users admin | ⭐⭐ | ⭐⭐ | 2j |

---

## ✅ Recommandation - Phase 2

**Pour avoir une app complète et bien notée, ajouter rapidement:**

1. **Gestion des Rendez-vous** (CRUD) → +30-40%
2. **Recherche patients** → +10%
3. **Export CSV** → +10%
4. **Dashboard simple** (nombre patients, RDV jour) → +20%

**Total temps estimation:** 3-4 jours

---

## 📌 Architecture pour ajouter RDV

```python
# models/rendezvous.py
def ajouter_rendezvous(patient_id, date_rdv, description):
    query = "INSERT INTO rendezvous (patient_id, date_rdv, description) VALUES (%s, %s, %s)"
    # ... execute

# views/secretaire.py
# Ajouter onglet "Rendez-vous"
# Tab 1: Patients (actuel)
# Tab 2: Rendez-vous (nouveau)

# views/medecin.py
# Ajouter section "Mon agenda"
```

---

## 🎨 Décision Proposée

**Option A - Production minimaliste** (1 semaine)
- App actuelle + RDV + recherche → **80% complet**

**Option B - Full stack** (2-3 semaines)
- Tout + factures + email → **95% complet**

**Option C - Maintenance seulement** (cette semaine)
- Corriger bugs actuels, optimiser code

---

Quelle option tu veux poursuivre?
