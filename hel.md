# 📌 Résumé du Projet – Gestion de Clinique (Python + MySQL + CustomTkinter)

---

# 🎯 1. Objectif du projet

Créer une application desktop de gestion de clinique avec :

* Interface graphique moderne
* Base de données MySQL
* Gestion des utilisateurs avec rôles (Médecin / Secrétaire)
* CRUD complet sur les patients et rendez-vous

---

# 🧰 2. Technologies utilisées

* Python 3
* CustomTkinter (interface graphique moderne)
* Tkinter ttk (Treeview pour tableaux)
* MySQL 8.x
* mysql-connector-python

---

# 🧱 3. Base de données

## Tables principales :

### users

* id
* email
* password
* role (medecin / secretaire)

### patients

* id
* name
* age
* phone

### rendezvous

* id
* patient_id (FK)
* date_rdv
* description

---

# 🔐 4. Système de connexion

* Authentification par email + password
* Vérification du rôle dans la base
* Redirection automatique :

  * medecin → interface médecin
  * secretaire → interface secrétaire

---

# 👨‍⚕️ 5. Interface Médecin

Fonctionnalités :

* Consultation des patients
* Visualisation des rendez-vous
* Interface lecture seule (READ)

---

# 🧑‍💼 6. Interface Secrétaire

Fonctionnalités :

* Ajouter patients
* Modifier patients
* Supprimer patients
* Gérer rendez-vous
* CRUD complet

---

# 🔄 7. Fonctionnalités CRUD

* CREATE → ajout de données
* READ → affichage (Treeview)
* UPDATE → modification
* DELETE → suppression avec confirmation

---

# ⚙️ 8. Architecture du projet

project/
│
├── main.py
├── db.py (connexion MySQL)
├── login.py
│
├── views/
│   ├── medecin.py
│   ├── secretaire.py
│
├── models/
│   ├── patient.py
│
└── utils/

---

# 🎨 9. Interface graphique

* CustomTkinter pour design moderne
* Treeview pour tableaux
* Frames pour organisation
* Boutons stylés
* Dark mode / Light mode

---

# 🔍 10. Fonctionnalités avancées (bonus)

* Recherche de patients
* Statistiques simples
* Export CSV
* Dashboard

---

# 🚨 11. Règles importantes

* Pas de SQL concaténé (obligatoire requêtes paramétrées)
* Fermeture des connexions MySQL
* Validation des champs
* Gestion des erreurs (try/except)

---

# 🚀 12. Plan de réalisation

1. Création base de données
2. Connexion MySQL
3. Login + rôles
4. Interface secrétaire (CRUD)
5. Interface médecin (READ)
6. Ajout fonctionnalités avancées
7. Amélioration UI

---

# 🏁 13. Résultat attendu

Une application fonctionnelle permettant :

* Gestion des patients
* Gestion des utilisateurs
* Séparation des rôles
* Interface moderne et propre
* Base de données structurée
