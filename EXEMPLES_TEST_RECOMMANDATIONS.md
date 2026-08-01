# Exemples de Test pour les Recommandations Personnalisées

## 📋 Types de Recommandations Disponibles

### 🍽️ Recommandations Alimentaires (Diet_Recommendation)
1. **Balanced whole-food diet.** - Régime équilibré à base d'aliments entiers (1002 cas)
2. **Calorie deficit, fiber boost, limit sugar.** - Déficit calorique, plus de fibres, limiter le sucre (315 cas)
3. **Mediterranean, reduce sat fat & sodium.** - Méditerranéen, réduire graisses saturées et sodium (571 cas)
4. **Low-glycemic, high-fiber; monitor carbs.** - Faible indice glycémique, riche en fibres, surveiller les glucides (112 cas)

### 🏃 Recommandations d'Exercice (Exercise_Recommendation)
1. **≥120 min cardio + weekly strength & mobility.** - 120+ min cardio + force et mobilité hebdomadaire
2. **150+ min moderate cardio + 2x strength/wk; start gradual.** - 150+ min cardio modéré + 2x force/semaine, commencer progressivement
3. **Maintain 90+ min mixed activity; add HIIT if cleared.** - Maintenir 90+ min activité mixte, ajouter HIIT si autorisé

---

## 🧪 Exemples de Test

### Exemple 1 : Jeune Actif en Bonne Santé
**Profil :**
- Âge: 25
- Genre: Homme
- IMC: 22 (normal)
- Statut Fumeur: Jamais fumé
- Niveau d'Activité: Très actif
- Type de Régime: Équilibré
- Niveau de Glucose: 85 (normal)
- Tension Artérielle: 120/80

**Résultat attendu :**
- 🍽️ **Balanced whole-food diet.** (régime équilibré)
- 🏃 **Maintain 90+ min mixed activity; add HIIT if cleared.** (maintenir activité)

---

### Exemple 2 : Personne avec Obésité et Diabète
**Profil :**
- Âge: 55
- Genre: Femme
- IMC: 35 (obésité)
- Statut Fumeur: Fumeur
- Niveau d'Activité: Sédentaire
- Type de Régime: Riche en protéines
- Niveau de Glucose: 180 (diabétique)
- Tension Artérielle: 140/90 (hypertension)

**Résultat attendu :**
- 🍽️ **Calorie deficit, fiber boost, limit sugar.** (déficit calorique, limiter sucre)
- 🏃 **150+ min moderate cardio + 2x strength/wk; start gradual.** (commencer progressivement)

---

### Exemple 3 : Personne Âgée avec Risque Cardiaque
**Profil :**
- Âge: 70
- Genre: Homme
- IMC: 28 (surpoids)
- Statut Fumeur: Ancien fumeur
- Niveau d'Activité: Légèrement actif
- Type de Régime: Méditerranéen
- Niveau de Glucose: 110 (pré-diabétique)
- Tension Artérielle: 135/85 (hypertension légère)

**Résultat attendu :**
- 🍽️ **Mediterranean, reduce sat fat & sodium.** (méditerranéen, réduire graisses)
- 🏃 **≥120 min cardio + weekly strength & mobility.** (cardio + force)

---

### Exemple 4 : Jeune avec IMC Très Élevé (Votre Cas)
**Profil :**
- Âge: 25
- Genre: Homme
- IMC: 70 (obésité morbide - très élevé)
- Statut Fumeur: Fumeur (Current smoker)
- Niveau d'Activité: Légèrement actif (Lightly Active)
- Type de Régime: Riche en protéines (High Protein)
- Niveau de Glucose: 120 (limite)
- Tension Artérielle: 120/80 (format: systolique/diastolique)

**Résultat attendu :**
- 🍽️ **Calorie deficit, fiber boost, limit sugar.** (déficit calorique important)
- 🏃 **150+ min moderate cardio + 2x strength/wk; start gradual.** (commencer doucement)

**⚠️ Note :** Le format de la tension artérielle doit être "120/80" (systolique/diastolique), pas juste "60"

---

### Exemple 5 : Personne avec Diabète Type 2
**Profil :**
- Âge: 45
- Genre: Femme
- IMC: 32 (obésité)
- Statut Fumeur: Non-fumeur
- Niveau d'Activité: Modérément actif
- Type de Régime: Végétarien
- Niveau de Glucose: 200 (diabétique)
- Tension Artérielle: 130/85

**Résultat attendu :**
- 🍽️ **Low-glycemic, high-fiber; monitor carbs.** (faible IG, surveiller glucides)
- 🏃 **≥120 min cardio + weekly strength & mobility.** (cardio régulier)

---

### Exemple 6 : Athlète en Forme
**Profil :**
- Âge: 30
- Genre: Homme
- IMC: 23 (normal)
- Statut Fumeur: Jamais fumé
- Niveau d'Activité: Très actif
- Type de Régime: Équilibré
- Niveau de Glucose: 90 (excellent)
- Tension Artérielle: 110/70 (optimal)

**Résultat attendu :**
- 🍽️ **Balanced whole-food diet.** (maintenir régime équilibré)
- 🏃 **Maintain 90+ min mixed activity; add HIIT if cleared.** (maintenir niveau)

---

## ⚠️ Notes Importantes

1. **Format Tension Artérielle** : Utiliser le format "120/80" (systolique/diastolique)
   - ❌ Incorrect: "60" ou "120"
   - ✅ Correct: "120/80" ou "140/90"
2. **IMC Normal** : 18.5 - 24.9
3. **IMC Surpoids** : 25 - 29.9
4. **IMC Obésité** : 30+
5. **Glucose Normal** : 70-100 mg/dL (à jeun)
6. **Glucose Pré-diabétique** : 100-125 mg/dL
7. **Glucose Diabétique** : >126 mg/dL

## 📝 Valeurs Exactes pour le Formulaire

### Statut Fumeur (Smoking_Status)
- "Non-smoker" (Non-fumeur)
- "Current smoker" (Fumeur)
- "Former smoker" (Ancien fumeur)

### Niveau d'Activité (Physical_Activity_Level)
- "Sedentary" (Sédentaire)
- "Lightly Active" (Légèrement actif)
- "Moderately Active" (Modérément actif)
- "Highly Active" (Très actif)

### Type de Régime (Diet_Type)
- "Balanced" (Équilibré)
- "Vegetarian" (Végétarien)
- "Vegan" (Végan)
- "Keto" (Keto)
- "High Protein" (Riche en protéines)
- "Mediterranean" (Méditerranéen)

## 🔍 Facteurs qui Influencent les Recommandations

- **IMC élevé** → Déficit calorique recommandé
- **Glucose élevé** → Limiter sucre, surveiller glucides
- **Hypertension** → Réduire sodium et graisses saturées
- **Âge avancé** → Commencer progressivement l'exercice
- **Sédentaire** → Recommandation d'exercice modéré à progressif
- **Actif** → Maintenir niveau d'activité

