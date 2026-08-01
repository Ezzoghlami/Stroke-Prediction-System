# Guide d'Utilisation du Frontend - Système de Prédiction d'AVC

## 📋 Prérequis

Assurez-vous d'avoir :
- Python 3.8+ installé
- Toutes les dépendances installées (`pip install -r requirements.txt`)
- Les modèles ML entraînés (exécutez `python train_all_models.py`)

## 🚀 Comment Lancer l'Application

### Étape 1 : Naviguer vers le dossier backend

```bash
cd backend
```

### Étape 2 : Lancer le serveur Django

```bash
python manage.py runserver
```

Vous devriez voir un message similaire à :
```
Starting development server at http://127.0.0.1:8000/
Quit the server with CTRL-BREAK.
```

### Étape 3 : Ouvrir le navigateur

Ouvrez votre navigateur web et allez à l'adresse :
```
http://127.0.0.1:8000/
```

ou

```
http://localhost:8000/
```

## 🎯 Utilisation de l'Interface

L'interface propose 3 onglets :

### 1. Prédiction AVC
- Remplissez le formulaire avec les informations du patient
- Cliquez sur "Prédire le Risque d'AVC"
- Le résultat affiche le risque (ÉLEVÉ/FAIBLE) et la probabilité

### 2. Prédiction Glucose
- Entrez les informations nécessaires
- Cliquez sur "Prédire le Niveau de Glucose"
- Le résultat affiche le niveau de glucose prédit et le statut

### 3. Recommandations
- Remplissez le formulaire avec les données du patient
- Cliquez sur "Obtenir les Recommandations"
- Les recommandations diététiques et d'exercice s'affichent

## 🔧 Dépannage

### Erreur : "Model files not found"
- Assurez-vous d'avoir exécuté `python train_all_models.py` depuis la racine du projet
- Vérifiez que les fichiers `.pkl` sont dans `backend/ml_app/`

### Erreur : "Module not found"
- Installez les dépendances : `pip install -r requirements.txt`

### Le serveur ne démarre pas
- Vérifiez que vous êtes dans le dossier `backend`
- Vérifiez que le port 8000 n'est pas déjà utilisé

## 📁 Structure des Fichiers

```
stroke_ml_project/
├── backend/
│   ├── ml_app/
│   │   ├── ml/          # Modèles ML
│   │   ├── views.py     # Vues API
│   │   └── urls.py      # URLs
│   └── manage.py
├── frontend/
│   ├── templates/
│   │   └── index.html   # Page principale
│   └── static/
│       ├── style.css    # Styles
│       └── script.js    # JavaScript
└── requirements.txt
```

## 🌐 API Endpoints

L'application expose 3 endpoints API :

- `POST /api/predict/stroke/` - Prédiction d'AVC
- `POST /api/predict/glucose/` - Prédiction de glucose
- `POST /api/predict/recommend/` - Recommandations

## ⚠️ Note

Pour la production, configurez :
- `DEBUG = False` dans `settings.py`
- Configurez `ALLOWED_HOSTS`
- Utilisez un serveur web (nginx + gunicorn)
- Configurez les fichiers statiques correctement

