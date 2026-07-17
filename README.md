# Goneo EV Charger — Home Assistant

Version 0.2.0

## Correction principale

Cette version évite que toutes les entités passent à **Indisponible** lorsque l’API Goneo répond temporairement `没有数据` (« aucune donnée »), notamment juste après un démarrage ou un arrêt de charge.

## Installation / mise à jour

Remplace les fichiers du dépôt GitHub par ceux de cette archive, puis dans HACS :

1. Ouvre **Goneo EV Charger**
2. Clique sur **Mettre à jour**
3. Redémarre Home Assistant
