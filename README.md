# EPSIMALA

Jeux éducatifs pour les 5-10 ans (lettres, nombres, mémoire, observation), avec la voix de Sélio.
Application web installable : elle fonctionne sans Internet et se met à jour toute seule.

## Installer sur un appareil
Ouvrir l'adresse de l'application (GitHub Pages), puis :
- **Android (Chrome)** : menu ⋮ → *Installer l'application*.
- **iPad / iPhone (Safari)** : bouton Partager → *Sur l'écran d'accueil*.
- **PC Windows (Edge ou Chrome)** : icône *Installer* dans la barre d'adresse.

## Mises à jour
Chaque modification envoyée sur la branche `main` est en ligne en 1 à 2 minutes. Les appareils installés
téléchargent la nouvelle version en arrière-plan et l'utilisent au lancement suivant.
Avant chaque publication : `python3 tools/release.py` (met à jour l'empreinte de version dans `docs/sw.js`).

## Contenu du dépôt
- `docs/` : l'application publiée (page, paquets audio, icônes, manifeste, service worker).
- `legacy/` : programme Windows (Electron) de la version 3.0.0-alpha.2 et code compilé de référence.
- `tools/release.py` : préparation d'une publication.

## Données et confidentialité
Les profils et la progression des enfants restent sur chaque appareil (IndexedDB). Rien n'est envoyé sur Internet.

## Crédits
- Voix de Sélio : synthèse Piper, modèle fr_FR-siwis-medium, données SIWIS (Université d'Édimbourg), licence CC BY 4.0.
- Illustrations : Fluent Emoji (Microsoft), licence MIT. Police : Fredoka (SIL Open Font License).
