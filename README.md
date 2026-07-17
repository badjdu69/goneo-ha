# Goneo EV Charger — intégration Home Assistant (prototype)

## Installation
1. Décompresse le ZIP.
2. Copie `custom_components/goneo_ev` dans `/config/custom_components/goneo_ev`.
3. Redémarre Home Assistant.
4. Paramètres → Appareils et services → Ajouter une intégration → **Goneo EV Charger**.
5. Renseigne le token capturé dans HTTP Toolkit et ton `pile_id`.

## Fonctions
- Démarrer la charge avec l’intensité choisie (6 à 32 A)
- Arrêter la charge
- Lire les mesures de la borne
- Lire le SOC configuré dans l’application

## Important
- Le token est un secret et peut expirer.
- Pour changer l’intensité en cours de charge : arrêter, changer le curseur, puis redémarrer.
- Les unités de `charge_kw`, `charge_kwh` et `meter_kwh` ne sont pas encore confirmées : elles sont exposées en valeurs brutes.
