-- Créer la base de données
CREATE DATABASE IF NOT EXISTS clinique;
USE clinique;

-- Table users
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(100) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    role VARCHAR(20) NOT NULL
);

-- Table patients
CREATE TABLE IF NOT EXISTS patients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    phone VARCHAR(20) NOT NULL,
    notes LONGTEXT
);

-- Table rendezvous
CREATE TABLE IF NOT EXISTS rendezvous (
    id INT AUTO_INCREMENT PRIMARY KEY,
    patient_id INT NOT NULL,
    date_rdv DATETIME NOT NULL,
    description TEXT,
    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
);

-- Table notes (messages du medecin vers secretaire)
CREATE TABLE IF NOT EXISTS notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    expediteur VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    date_envoi DATETIME DEFAULT CURRENT_TIMESTAMP,
    lu TINYINT(1) DEFAULT 0
);

-- Insérer des utilisateurs de test
INSERT INTO users (email, password, role) VALUES
('medecin@clinique.com', '2a0ff34736f53a8f05fa603c63810441$86dcd6a4f898989e2da19c785b168babd3895cc48b62bea031ef2cb39d60fd4e', 'medecin'),
('secretaire@clinique.com', '2ad257d2148a894af9d18bdb9879b3b5$382b3219096bd2b4a655e87781676998f5e7e30e126f91b625e62e9b156b6277', 'secretaire');

-- Insérer des patients de test
INSERT INTO patients (name, age, phone) VALUES
('Jean Dupont', 35, '0612345678'),
('Marie Martin', 28, '0623456789'),
('Pierre Bernard', 52, '0634567890');
