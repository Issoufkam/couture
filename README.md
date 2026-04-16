# Mon Couturier - Backend API

**Mon Couturier** est une plateforme moderne de gestion pour les ateliers de couture en Afrique. Elle permet de digitaliser la relation entre les tailleurs, leurs clients et les livreurs partenaires.

## 🚀 Fonctionnalités Clés

- **Offline-First (WatermelonDB Sync)** : Synchronisation bidirectionnelle robuste pour un usage sans connexion internet stable.
- **Authentification OTP** : Système sécurisé par numéro de téléphone (standard ivoirien +225).
- **Gestion Multi-Rôles (RBAC)** : Client, Tailleur (Chef d'Atelier), Employé et Livreur.
- **Messagerie Interne** : Chat contextualisé pour chaque commande.
- **Logistique & Livraisons** : Assignation automatique des livreurs et suivi du statut.
- **Catalogue de Modèles** : Catalogue privé par atelier pour présenter les collections.
- **Paiements & Audit** : Historique des transactions pour une comptabilité transparente.

## 🛠️ Stack Technique

- **Framework** : Django 5.x / Django REST Framework
- **Base de données** : MySQL (compatible UUID pour la sync mobile)
- **Documentation** : Swagger / OpenAPI (drf-spectacular)
- **Authentification** : JWT (JSON Web Tokens)
- **Sécurité** : Throttling, Permissions personnalisées, Normalisation des numéros.

## 📦 Installation

1. **Cloner le projet**
   ```bash
   git clone https://github.com/Issoufkam/couture.git
   cd couture
   ```

2. **Créer l'environnement virtuel**
   ```bash
   python -m venv env
   source env/bin/activate  # Sur Windows: env\Scripts\activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

4. **Migrations**
   ```bash
   python manage.py migrate
   ```

5. **Lancer le serveur**
   ```bash
   python manage.py runserver
   ```

## 📄 Documentation API
Une fois le serveur lancé, accédez au Swagger :
[http://127.0.0.1:8000/api/schema/swagger-ui/](http://127.0.0.1:8000/api/schema/swagger-ui/)

---
Déployé par **Issoufkam**.
