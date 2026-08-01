# Exemples de Test pour la Prédiction d'AVC

## Cas 1 : Risque ÉLEVÉ (OUI) - Patient à haut risque

**Caractéristiques du patient :**
- **Âge:** 75 ans
- **Genre:** Homme
- **Hypertension:** Oui (1)
- **Maladie Cardiaque:** Oui (1)
- **Marié(e):** Oui
- **Type de Travail:** Indépendant
- **Type de Résidence:** Urbain
- **Glucose Moyen:** 250 mg/dL (élevé)
- **IMC:** 35 (obésité)
- **Statut Fumeur:** Fumeur

**Résultat attendu :** **OUI** (Risque d'AVC détecté)
**Probabilité attendue :** > 30%

---

## Cas 2 : Risque FAIBLE (NON) - Patient à faible risque

**Caractéristiques du patient :**
- **Âge:** 30 ans
- **Genre:** Femme
- **Hypertension:** Non (0)
- **Maladie Cardiaque:** Non (0)
- **Marié(e):** Oui
- **Type de Travail:** Privé
- **Type de Résidence:** Urbain
- **Glucose Moyen:** 85 mg/dL (normal)
- **IMC:** 22 (normal)
- **Statut Fumeur:** Jamais fumé

**Résultat attendu :** **NON** (Pas de risque d'AVC)
**Probabilité attendue :** < 30%

---

## Notes importantes

- Le seuil de décision est maintenant fixé à **30%** (au lieu de 50% par défaut)
- Si la probabilité ≥ 30% → **OUI** (Risque d'AVC)
- Si la probabilité < 30% → **NON** (Pas de risque)

### Facteurs qui augmentent le risque :
- Âge élevé (> 65 ans)
- Hypertension
- Maladie cardiaque
- Glucose élevé (> 200 mg/dL)
- IMC élevé (> 30)
- Fumeur actif

### Facteurs qui diminuent le risque :
- Jeune âge (< 40 ans)
- Pas d'hypertension
- Pas de maladie cardiaque
- Glucose normal (< 100 mg/dL)
- IMC normal (18.5-25)
- Jamais fumé


