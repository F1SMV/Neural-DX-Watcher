# 🛰️ Neural DX Watcher 14.3

> Plateforme de monitoring DX en temps réel pour radioamateurs — F1SMV / JN23
> Raspberry Pi 4 · Flask · SQLite · Leaflet.js · WSJT-X · Adaptive AI Insight Engine

---

## 📸 Aperçu

![Aperçu du Dashboard](apercu.png)

---

## Table des matières

- [Présentation](#-présentation)
- [Stack technique](#-stack-technique)
- [Historique des versions](#-historique-des-versions)
  - [v14.2 — Bouton de thème réparé, thèmes Dark et Matrix](#v142--bouton-de-thème-réparé-thèmes-dark-et-matrix-actuel)
  - [v14.1 — Alpha-5 et mise à jour TLE quotidienne](#v141--alpha-5-et-mise-à-jour-tle-quotidienne)
  - [v14.0 — Mémoire nocturne, Auto-Test mesuré, démarrage automatique](#v140--memoire-nocturne-auto-test-mesure-demarrage-automatique)
  - [v13.5 — Synchronisation des satellites et contrôle TLE](#v135--synchronisation-des-satellites-et-contrôle-tle)
  - [v13.4 — Pavé radioamateur et flux RSGB](#v134--pavé-radioamateur-satellites-et-flux-rsgb)
  - [v13.3 — Satellites lisibles, AI Insight pédagogique](#v133--satellites-lisibles-ai-insight-pédagogique)
  - [v13.2 — Pavés expérimentaux AI Insight](#v132--pavés-expérimentaux-ai-insight)
  - [v13.1 — Consolidation & préparation de publication](#v131--consolidation--préparation-de-publication)
  - [v13.0 — Adaptive Insight Engine](#v130--adaptive-insight-engine)
  - [v12.7 — Fixes & Polish](#v127--fixes--polish)
  - [v12.6 — VOACAP HF Propagation](#v126--voacap-hf-propagation)
  - [v12.5 — AI Insight Engine (naissance)](#v125--ai-insight-engine-naissance)
  - [v12.2 — MSK144 & Satellites](#v122--msk144--satellites)
  - [v12.1 — Beacons & Lightning](#v121--beacons--lightning)
  - [v11.x — Données & Infrastructure](#v11x--données--infrastructure)
  - [v9.5 — Fondations & Roadmap](#v95--fondations--roadmap)
- [Page AI Insight — Architecture détaillée](#-page-ai-insight--architecture-détaillée)
- [Déploiement](#-déploiement)
- [APIs disponibles](#-apis-disponibles)

---

## 🎯 Présentation

Neural DX Watcher est une application web personnelle de monitoring DX pour radioamateurs. Elle agrège en temps réel les spots du cluster DX telnet, les décodages WSJT-X en UDP local, les données de propagation solaire (SFI/K/A), la météo espace, les balises VHF/UHF, le suivi satellitaire SGP4 et les corrélations météo/foudre.

Depuis la v12.5, l'application embarque un **moteur d'intelligence artificielle adaptatif** qui prédit les ouvertures de propagation, mesure ses erreurs, et s'auto-optimise chaque nuit — une ambition expérimentale pour un projet solo sur Pi.

---

## 🔧 Stack technique

| Composant | Technologie |
|-----------|-------------|
| Backend | Python / Flask (environnement virtuel local observé : Python 3.13) |
| Base de données | SQLite (`analytics.sqlite`, `predictor.sqlite`) |
| Frontend | Leaflet.js, SortableJS, Space Grotesk / IBM Plex Mono |
| Données solaires | NOAA SWPC (SFI, K, A) |
| Propagation HF | VOACAP (intégré v12.6) |
| Météo/Tropo | Open-Meteo (850hPa, humidité, CAPE) |
| Foudre | Blitzortung MQTT (grille 3×3 autour du QTH) |
| Signaux reçus | PSK Reporter MQTT + HTTP fallback |
| WSPR | wspr.live |
| Satellites | Space-Track OMM quotidien (TLE, principal depuis v14.1), AMSAT et CelesTrak (secours), SatNOGS (fréquences), SGP4 |
| Cluster DX | Telnet (dxfun.com:8000, dxc.k0xm.net:7300, dxc.nc7j.com:7373) |
| WSJT-X | UDP local port 2237 (décodages temps réel) |
| Balises VHF | dl0tud.tu-dresden.de (CSV IARU R1, auto-update mensuel) |

---

## 📜 Historique des versions

---
### v14.3 — Fiabilité des données ← ACTUEL

**Période :** décembre 2026  
**Statut :** en exploitation sur Raspberry Pi depuis le 5 décembre 2026 (lancement manuel), sans redémarrage ni erreur. Branche `v14.3-dev

### v14.2 — Bouton de thème réparé, thèmes Dark et Matrix ← ACTUEL

**Période :** décembre 2026  
**Statut :** testé sur Raspberry Pi ; thème Matrix à revérifier après retrait du filtre vert des cartes.

#### Changements par rapport à v14.1

- **Bouton 🔆 « Changer de thème » réparé.** Depuis la v9.2, `toggleTheme()` réappliquait toujours le thème cockpit : le bouton ne faisait rien. Il fait maintenant tourner trois thèmes : **SoftTech** (cyan, défaut) → **Dark** (anthracite, accents ambre) → **Matrix** (noir, vert phosphore).
- **Choix mémorisé.** Le thème choisi (`localStorage.userTheme`) est conservé après rechargement et prioritaire sur le thème par défaut des modes CLASSIC / SMART / COCKPIT. Sans choix, chaque mode garde son apparence habituelle.
- **Dark et Matrix habillés en entier.** Le skin v9.6 codait le cyan en dur ; un bloc CSS dédié recolore titre, boutons, en-têtes, pavés, tableaux et champs. Les cartes Leaflet gardent leurs couleurs d'origine dans tous les thèmes.
- **Graphiques.** `getCssVar()` lit désormais les variables sur `body` : les graphiques Chart.js prennent les couleurs du thème actif.
- **Thème « Smart » retiré du cycle.** Il reste le thème interne des modes SMART / COCKPIT ; choisi en CLASSIC, il affichait le panneau Smart par erreur.

#### Fichiers modifiés

`templates/index.html` ; `webapp.py` (`APP_VERSION`) ; `version.json`, `start.sh`, `README.md`, `README_EN.md`.

---

### v14.1 — Alpha-5 et mise à jour TLE quotidienne

**Période :** novembre 2026  
**Statut :** à valider sur Raspberry Pi après déploiement.

#### Changements par rapport à v14.0

**Satellites — NORAD au-delà de 99999**

- **Notation Alpha-5 :** le parseur TLE accepte désormais la notation Alpha-5 du NORAD (lettre + 4 chiffres, sans I ni O). Par exemple `A1101` désigne 101101, UNNE-1B (HADES-E2). Le format texte AMSAT ne contenait pas ces numéros.
- **Mise à jour quotidienne par Space-Track :** `deploy/omm_spacetrack.sh` télécharge chaque nuit les éléments orbitaux (OMM JSON) des satellites actifs de `data/satellites_config.json` vers `data/omm_local.json`. Le script est planifié par cron à 04:30. Voir `deploy/README-omm-spacetrack.md`.
- **Source locale en premier :** `data/omm_local.json` est lu en premier lors du chargement des TLE, avant les sources de secours (AMSAT, CelesTrak).
- **Identifiants hors dépôt :** `~/.config/neural-dx/spacetrack.env`, droits `600`, jamais versionné.
- **Synchronisation :** `tools/sync_satellites.py` utilise `data/omm_local.json` comme source TLE supplémentaire. Une source injoignable n'interrompt plus la synchronisation.

**Diagnostic**

- Les échecs de téléchargement TLE sont journalisés au niveau `WARNING` (au lieu de `DEBUG`), avec le type d'erreur. Une panne silencieuse ne peut plus passer inaperçue.

**Démarrage**

- `start.sh` : la vérification des dépendances est corrigée (import explicite de `importlib.util`). Sans cette correction, le test échouait et les dépendances étaient réinstallées à chaque lancement.
- `start.sh` refuse un lancement manuel si le service systemd `neural-dx-watcher.service` tourne déjà.

#### Vérifications après déploiement

- `./start.sh` : le log affiche `TLE locale data/omm_local.json: N satellites` puis `N/N satellites d'intérêt trouvés`.
- `~/Neural-DX-Watcher/deploy/omm_spacetrack.sh` affiche `Space-Track OK: N objets`.
- `tail -5 ~/Neural-DX-Watcher/omm_spacetrack.log` montre une ligne `Space-Track OK` datée de la nuit.
- `python3 tools/sync_satellites.py` affiche le rapport ; n'ajouter `--write` qu'après relecture (sauvegarde `.bak`).
- `python3 -m unittest test_tle_omm test_sync_satellites -v` : tous les tests passent.

#### Limites connues

- L'ajout d'un satellite se fait en éditant `data/satellites_config.json` : la page ne le permet pas encore. Le téléchargement Space-Track ne couvre que les satellites de ce fichier.
- CelesTrak reste injoignable depuis le Pi : il n'est qu'un secours.
- La mise à jour quotidienne doit être installée sur chaque machine (identifiants et cron, voir le README dédié).
- `tools/sync_satellites.py` ne modifie le registre qu'avec `--write`. Vérifier que l'application lit bien `data/ham_satellites.json`.

#### Fichiers modifiés

`webapp.py` (parseur Alpha-5, journalisation WARNING, chargement de `omm_local.json`) ; `tle_omm.py` et `test_tle_omm.py` (nouveaux) ; `deploy/omm_spacetrack.sh` et `deploy/README-omm-spacetrack.md` (nouveaux) ; `tools/sync_satellites.py`, `tools/README-sync-satellites.md` et `test_sync_satellites.py` ; `start.sh`, `version.json`, `README.md`.

---

### v14.0 — Mémoire nocturne, Auto-Test mesuré, démarrage automatique

- **Mémoire** : le backtester agrège les spots dans SQLite au lieu de les charger en Python. Sur le Pi, la croissance nocturne de la webapp (+17 Mo par cycle) disparaît : mesure du 15 au 17 novembre, écart inférieur à 2 Mo.
- **Auto-Test** : la probabilité est le taux mesuré de jours d'écoute où la bande a été entendue à cette heure UTC (30 jours, 7 jours minimum). La table fixe ne sert que de repli, signalé à l'écran comme non calibré.
- **Services** : `deploy/install_services.sh` installe le service systemd de l'application et la synchronisation hebdomadaire des satellites (dimanche 05:30).
- **Diagnostic** : `tools/diag_memory.py` donne le verdict de croissance mémoire à partir du journal RSS nocturne.
- **Prévision HF** : l'accueil et l'insight lisent le même modèle interne (`voacap_model.py`) : heure solaire au point milieu, LUF continue en distance, libellés « estimation interne » et « score modèle ». Vérifié : 192 comparaisons, aucun écart.

---

### v13.5 — Synchronisation des satellites et contrôle TLE

**Période :** novembre 2026  
**Statut :** à valider sur Raspberry Pi après déploiement.

#### Changements par rapport à v13.4

**Satellites — NORAD et TLE automatiques**

- **NORAD automatique :** `tools/sync_satellites.py` retrouve le numéro NORAD de chaque satellite du registre dans SatNOGS, y compris par l'alias entre parenthèses (ex. « AO-129 (ERMINAZ-2U) »). 26 numéros trouvés automatiquement au premier passage.
- **Contrôle TLE :** les éléments orbitaux sont lus sur AMSAT (`nasa.all`), CelesTrak étant injoignable depuis le Pi. Un satellite reçoit `tle_disponible: true` si son NORAD figure dans ces éléments.
- **Règles de statut :** un satellite « à venir » sans NORAD passe en « statut non confirmé », un lancement annoncé devant être documenté. Un TLE absent ne modifie pas le statut opérationnel : un satellite actif sans TLE reste actif, mais ne peut pas être suivi.
- **Découverte en rapport seul :** les nouveaux satellites SatNOGS (à venir ou lancés depuis moins de 180 jours) sont listés dans le rapport. Ils n'entrent dans le registre qu'avec `--discover`, pour ne pas surcharger la page.
- **Garde côté serveur :** `POST /api/satellites/config` refuse d'activer un satellite absent du cache TLE (HTTP 409, « TLE indisponible », avec les noms). Le refus ne dépend pas de l'interface.

**Corrections de données**

- **LilacSat-2 :** NORAD 40908 (et non 39444, qui est FUNcube-1 / AO-73) dans `SATELLITES_DEFAULT`.
- **QO-100 (Es'hail-2 / P4A) :** statut actif, confirmé par l'exploitation.
- **AO-129 et AO-130 (ERMINAZ-2U/2V) :** statut actif (en service selon AMSAT-DL) ; pas encore de TLE, donc non suivables.

#### Nouvelles API (v13.5)

| Endpoint | Description |
|----------|-------------|
| `POST /api/satellites/config` | Activation des satellites suivis ; refus (HTTP 409) de tout satellite absent du cache TLE |

#### Vérifications après déploiement

- `python3 -m unittest test_sync_satellites test_enrich_satellites` affiche 32 tests OK.
- `python3 tools/sync_satellites.py` affiche le rapport ; n'ajouter `--write` qu'après relecture (sauvegarde `.bak`).
- Tenter d'activer AO-129 depuis le sélecteur : le refus « TLE indisponible » doit apparaître tant qu'aucun TLE n'est publié.

#### Limites connues

- Neuf satellites attendent encore un NORAD saisi à la main : CAS-7A, CAS-7C, CAS-8A/8B/8C/8D (groupe), BY70-8, CRAC-01, REALOP, CubeSat AMSAT sur Artemis, CSSARC, SIDLOC PQ-03 à 06 et NIS-PQ (groupe). Les entrées de groupe doivent d'abord être découpées en satellites individuels.
- La synchronisation n'est pas planifiée : elle se lance à la demande.
- CelesTrak est injoignable depuis le Pi (timeout) : seule la source AMSAT est utilisée pour les TLE.
- `tle_disponible` dans le registre est indicatif ; la garde serveur s'appuie sur le cache TLE réel.
- Limites de v13.4 inchangées : registre mis à jour à la main, croissance mémoire nocturne.

#### Fichiers modifiés

`tools/sync_satellites.py` et `test_sync_satellites.py` (nouveaux) ; `tools/enrich_satellites.py` et `test_enrich_satellites.py` ; `data/ham_satellites.json` ; `webapp.py` (NORAD LilacSat-2, garde d'activation, `APP_VERSION`) ; `start.sh`, `version.json`, `README.md`, `README_EN.md`.

---

### v13.4 — Pavé radioamateur satellites et flux RSGB

**Période :** novembre 2026  
**Statut :** à valider sur Raspberry Pi après déploiement.

#### Changements par rapport à v13.3

**Actualités DX**

- **Flux RSGB :** DX-World renvoie HTTP 403 depuis le Pi. Remplacé par le flux RSGB GB2RS DX News. Sources du briefing : ARRL, NG3K, RSGB.

**Satellites — pavé « Radioamateur »**

- **Registre curé :** `data/ham_satellites.json` recense 39 satellites sur 7 sources, avec statut (à venir, en déploiement, actif, statut non confirmé, hors service), date de lancement publiée, fréquences et indicateur « récemment actif ».
- **Confirmation croisée :** un satellite n'est confirmé qu'avec au moins 2 sources distinctes. Une source citée deux fois ne compte qu'une fois.
- **Statistiques :** total, nombre de satellites confirmés et nombre d'actifs récemment.
- **Sans réseau :** le pavé se lit dans le registre local ; la page ne dépend d'aucune source externe.

#### Nouvelles API (v13.4)

| Endpoint | Description |
|----------|-------------|
| `GET /api/satellites/ham_radar` | Pavé radioamateur : satellites groupés par statut, avec sources et confirmation |

#### Vérifications après déploiement

- `python3 -m unittest test_ham_radar` affiche 17 tests OK.
- `curl -s http://localhost:8000/api/satellites/ham_radar` renvoie du JSON avec les groupes `a_venir`, `en_deploiement`, `actif`, `statut_inconnu` et `hors_service`.

#### Limites connues

- Le registre est mis à jour à la main ; son champ `updated` indique sa date.
- La page se rafraîchit toutes les 30 minutes.
- Croissance mémoire nocturne de la webapp (≈ +17 Mo par nuit) : à traiter avant la v14 (voir la clôture Phase 0).
- DX-World reste bloqué (403) : aucun contournement n'est prévu.

#### Fichiers modifiés

`ham_radar.py` et `test_ham_radar.py` (nouveaux), `data/ham_satellites.json` (nouveau, versionné grâce à une exception dans `.gitignore`), `webapp.py`, `templates/satellites.html`, `.gitignore`, `start.sh`, `version.json`, `README.md`, `README_EN.md`.

---

### v13.3 — Satellites lisibles, AI Insight pédagogique

**Période :** octobre 2026  
**Statut :** version en cours de validation sur Raspberry Pi. Les vérifications de la section dédiée restent à faire après déploiement.

#### Changements par rapport à v13.2

**Satellites**

- **Co-visibilité rétablie :** la route `GET /api/satellites/covisibility/<norad>` manquait, d'où le message « Erreur réseau lors du calcul ». Elle calcule désormais, sur 48 h au pas d'une minute, les fenêtres où le satellite est au-dessus de l'horizon à la fois depuis le QTH et depuis le locator du correspondant (format Maidenhead contrôlé).
- **Bandeau des satellites modifiés :** chaque ajout ou retrait de la liste active est journalisé (`data/satellites_changes.json`) et affiché avec son nom et son NORAD jusqu'à acquittement (« OK, compris »). Le premier lancement crée l'instantané de référence sans afficher de bandeau.
- **Retrait direct :** le bandeau « TLE indisponible » propose un bouton **✕ Retirer** par satellite. Le bouton ⚙ « Gérer » est mis en évidence et son texte corrigé.

**AI Insight**

- **Tendance HF lisible :** en-têtes explicites (Activité récente, Activité habituelle, Variation, Fiabilité z), infobulles, et légende de lecture en 14 px orange.
- **Mobile :** sur téléphone, le tableau devient une carte par bande, sans défilement horizontal.
- **Icône :** icône de la marque en tête de page et icône d'onglet du navigateur.

**Version :** `APP_VERSION = '13.3'`. Les messages d'erreur de la tendance renvoient à webapp.py v13.3.

#### Nouvelles API (v13.3)

| Endpoint | Description |
|----------|-------------|
| `GET /api/satellites/covisibility/<norad>?locator=IO91` | Fenêtres 48 h de co-visibilité entre le QTH et le locator du correspondant |
| `GET /api/satellites/changes` | Ajouts et retraits de satellites non acquittés |
| `POST /api/satellites/changes/ack` | Acquitte tous les changements affichés |

#### Vérifications après déploiement

- `curl -s "http://localhost:8000/api/satellites/covisibility/25544?locator=JN23"` renvoie du JSON (code 200), avec `windows` ou un `error` explicite.
- Retrait d'AO-92 et AO-109 par « ✕ Retirer » : le bandeau des changements apparaît avec les noms, puis disparaît après « OK, compris ».

#### Limites connues

- **Modèle HF par paire** (`predictor.py`) : déployé sur le Pi. Probabilité HF moyenne d'environ 0,35 sur la dernière heure (13 prédictions) ; l'échantillon reste petit. Le pouvoir de classement varie selon la période.
- **Auto-Test** : les probabilités proviennent d'une table d'activité fixe (× 1,1 en FT8), non calibrée. Elles ne reflètent pas le modèle HF et seront remplacées par des taux mesurés.
- `start.sh` et `version.json` doivent être passés en 13.3 au moment du déploiement.
- La co-visibilité repose sur les TLE en cache et une résolution d'une minute.

#### Fichiers modifiés

- `webapp.py` : `APP_VERSION`, route de co-visibilité, journal des changements (`_sync_sat_changes`), routes `changes` et `changes/ack`.
- `predictor.py` : modèle HF par paire bande × préfixe (30 jours, lissage vers le taux global).
- `templates/satellites.html` : bandeau des changements, bouton ✕ Retirer, bouton ⚙ Gérer.
- `templates/ai_insight.html` : colonnes et légende de la tendance HF, cartes mobiles, icône.

---

### v13.2 — Pavés expérimentaux AI Insight

**Période :** octobre 2026  
**Statut :** version en cours de validation sur Raspberry Pi. Les pavés marqués **[EXPÉRIMENTAL]** sont des mesures en cours de validation : ils ne constituent pas une prévision validée et ne doivent pas guider une décision de trafic.

#### Changements par rapport à v13.1

- **Carte HF honnête :** pour les bandes HF, la probabilité affichée est désormais le **taux de base réalisé** (part des fenêtres de 3 h où au moins un spot a été reçu), accompagné de la mention « Modèle HF non démontré ». Le score HF précédent n'avait pas de pouvoir discriminant hors échantillon (AUC ≈ 0,51, gain de Brier négatif) ; il n'est plus affiché.
- **Modèle HF de tendance (backend) :** les prévisions HF reposent sur un modèle préfixe × bande × tranche horaire UTC (fenêtres de 3 h), calculé sur 120 jours d'historique, avec un a priori pondéré vers le taux de base. Validation hors échantillon sur 4 blocs temporels : AUC de 0,73 à 0,78. Le gain de Brier par rapport au taux de base n'est pas constant d'un découpage à l'autre : la carte affiche donc le taux de base, pas le score.
- **Détection de dérive :** pour chaque bande HF, comparaison de la part des préfixes entendus par fenêtre de 3 h sur les 14 derniers jours et sur les 60 jours précédents (test de Welch, statistique z). Un état **hausse** ou **baisse** n'est signalé que si |z| ≥ 3 et si l'écart est d'au moins 2 points.
- **Bande « Unknown »** exclue du calcul de tendance.

#### Pavés expérimentaux

| Pavé | Statut | Ce qu'il affiche | Limite actuelle |
|------|--------|------------------|-----------------|
| Carte HF (encadré probabilité) | [EXPÉRIMENTAL] | Taux de base réalisé par bande, sans score | Mention « Modèle HF non démontré » |
| Tendance HF par bande | [EXPÉRIMENTAL] | Hausse / baisse / stable / insuffisant, avec valeurs récentes, de référence, écart et z | État « insuffisant » tant que le seuil de 20 fenêtres par période n'est pas atteint |
| Précision & calibration | [EXPÉRIMENTAL] | Brier, ECE, gain et courbe score → réalité pour ES, tropo et HF | HF : ne compte que les prévisions postérieures à la bascule `HF_V2_SINCE_TS` ; échantillon encore faible |
| Auto-Test | [EXPÉRIMENTAL] | Prédictions émises, confirmées, score de fraîcheur | Échelle du score à confirmer |
| État des modules | Exploitable | État de chaque module, cause probable et remède | — |

Les pavés sont déplaçables (glisser-déposer) ; l'ordre est mémorisé dans le navigateur.

#### Conditions pour des chiffres corrects

- **Tendance HF :** au moins **20 fenêtres de 3 h d'écoute** (≈ 60 h) dans la période récente (14 jours) **et** dans la période de référence (60 jours). Avec un Raspberry Pi qui écoute en continu, le minimum est atteint après **environ 2,5 semaines** de fonctionnement ; la référence complète de 60 jours demande **environ 10 semaines**. Une coupure du Pi allonge ce délai d'autant.
- **Constat à la rédaction (17/10/2026) :** 56 fenêtres sur 120 jours d'historique, soit environ 168 h d'écoute enregistrée. Toutes les bandes restent à « insuffisant ». Ce constat doit être revérifié sur la base de la version déployée.

#### Limites connues

- **Calibration HF :** seules les prévisions HF postérieures à la bascule `HF_V2_SINCE_TS` (calibration.py) sont comptées ; les anciennes sont exclues. L'échantillon reste faible au départ.
- **Élévation solaire au point milieu :** testée hors échantillon (gain de 0,01 à 0,02 AUC au-delà du taux bande × préfixe et de l'heure). Non intégrée au scoring : statut NON VALIDÉ.
- **SFI et Kp historiques :** non enregistrés (`solar_log` vide). Le modèle HF n'utilise pas l'indice d'ionisation.
- **Généralisation :** les mesures de v13.2 reposent sur une seule station et un historique de 120 jours. Elles ne sont pas généralisables à d'autres QTH sans nouvelle validation.

#### Fichiers modifiés

- `webapp.py` : nouvelle route `GET /api/insight/trend.json`, insérée avant la route de diagnostic.
- `predictor.py` : modèle de tendance HF, détection de dérive, compteurs de fenêtres par période, exclusion de « Unknown ».
- `templates/ai_insight.html` : pavé « Tendance HF par bande », badges de dérive sur les lignes HF, explication des conditions.
- `calibration.py` : bascule HF (`HF_V2_SINCE_TS`) ; la calibration HF ignore les prévisions antérieures.

---

### v13.1 — Consolidation & préparation de publication

**Période :** octobre 2026  
**Statut :** version de travail observée localement ; publication et validation fonctionnelle à confirmer.

Cette étape poursuit les développements du moteur adaptatif introduit en v13.0. Les fichiers locaux examinés montrent des travaux sur la page **AI Insight**, la calibration, les notifications et les composants d'interface. Les points ci-dessous décrivent le **périmètre de travail observé**, et non une liste de fonctionnalités toutes vérifiées en production.

#### Évolutions et fichiers observés

- **AI Insight :** modifications en cours dans `templates/ai_insight.html` ; présence d'une variante `templates/ai_insightv13.1.html` à comparer avant publication.
- **Calibration et prédiction :** présence de `calibration.py` et modifications locales de `analytics.py` ; vérifier l'intégration et les résultats de calibration sur des prédictions réelles.
- **Adaptive Insight Engine :** répertoire `adaptive/` présent avec FSM, backtesting, optimisation, registre de modèles, QualityGate, DriftMonitor, NightlyCycle et tests associés ; état opérationnel à confirmer par les tests de la version publiée.
- **Interface Auto-Test :** composants CSS/JavaScript présents à la fois sous `static/` et `static/widgets/`. Les fichiers ne sont pas identiques ; vérifier leurs références et conserver uniquement les versions effectivement utilisées.
- **Alertes :** modifications locales de `ntfy_alerts.py` et présence de `static/storm-alert.js` ; vérifier les scénarios de notification avant de déclarer ces fonctionnalités livrées.
- **Maintenance :** modifications de `start.sh`, `webapp.py` et `templates/index.html` ; nettoyage des anciens scripts de correctifs et des copies de sauvegarde de `webapp.py` dans l'arbre de travail Git.
- **Documentation :** README français et anglais harmonisés, avec historique présenté de la version la plus récente à la plus ancienne.

#### Validation avant publication

- Exécuter les tests applicables au moteur adaptatif et vérifier le démarrage via `./start.sh`.
- Vérifier les routes/API réellement exposées, en particulier la disponibilité du calcul VOACAP et les indicateurs de calibration.
- Confirmer les références aux fichiers statiques et aux templates avant de supprimer des doublons apparents.
- Ne pas publier les bases SQLite, les journaux, les fichiers de configuration privés ou les jetons d'API ; vérifier `git status` et `git diff --cached` avant le push.
- **Infrastructure locale :** des erreurs EXT4 ont été détectées sur la carte SD lors des sauvegardes d'octobre 2026. Réparer le système de fichiers hors ligne et valider une restauration avant de considérer l'image système comme une sauvegarde fiable.

---

### v13.0 — Adaptive Insight Engine

**Date :** 26 septembre – 1er octobre 2026

Version la plus ambitieuse. L'AI Insight Engine devient **adaptatif** : il prédit, mesure ses erreurs, s'optimise automatiquement chaque nuit, et boucle sur lui-même. Développé contre un CDC de 31 sections — 9 sections livrées, 69/69 tests unitaires.

#### Livraisons v13.0

| Section | Module | Lignes | Tests | Status |
|---------|--------|--------|-------|--------|
| §8 | PropagationFSM (7 états × 5 bandes) | 460 | 10/10 | ✅ |
| §12 | Backtester (ECE / Brier / F1) | 200 | 8/8 | ✅ |
| §13 | Optimizer (grid search) | 210 | 8/8 | ✅ |
| §14 | Models (versioning, lifecycle) | 280 | 14/14 | ✅ |
| §14b | Scoring live depuis `active_model.config` | — | — | ✅ |
| §15 | QualityGate (4 checks) | 165 | 14/14 | ✅ |
| §24 | Auto-Test (feedback loop live) | 270 | 5/5 | ✅ |
| §25 | DriftMonitor | 180 | 4/4 | ✅ |
| §32 | NightlyCycle (3h UTC, 7j/14j/30j) | 280 | 6/6 | ✅ |

#### Nouveau mode radio : JTTY

**JTTY** (WSJT-X 3.2.0-rc1) intégré dans le scoring, les filtres et les badges UI. Mode numérique non synchronisé proposé par K1JT, proche du RTTY. Plan de bande préliminaire : 11 fréquences de rendez-vous (1.838–144.160 MHz). Couleur UI : orange `#ff9e2c`.

#### Widget Auto-Test

Nouveau panneau dans la page AI Insight : **🔄 Auto-Test (Feedback Loop)**. Affiche en temps réel les prédictions émises, les validations reçues et le score de fraîcheur. Légende bilingue FR/EN (14px, orange) pour guider la lecture des métriques.

---

### v12.7 — Fixes & Polish

**Date :** Septembre 2026

- Fix des indicatifs WSPR (formats `/P`, `/MM`, etc.)
- Correction de la géolocalisation DX pour certaines entités DXCC après le fix cty.dat v11
- Extension des bandes VOACAP couvertes dans le calcul de propagation
- Stabilisation du drag & drop des panneaux (SortableJS)
- Badge expédition : indicateur visuel pour les préfixes rares actifs

---

### v12.6 — VOACAP HF Propagation

**Date :** Septembre 2026

Intégration de **VOACAP** (Voice of America Coverage Analysis Program), standard de référence pour la prédiction de propagation HF point-à-point :

- Calcul backend Python des probabilités de circuit par bande (80m→10m) pour un chemin QTH → zone cible
- Panneau visuel dans AI Insight avec probabilités par bande et heure UTC
- Note explicative : le calcul couvre **un chemin spécifique**, pas l'activité globale de la bande

---

### v12.5 — AI Insight Engine (naissance)

**Date :** Septembre 2026 — *Version charnière*

C'est ici que Neural DX Watcher change de nature. Jusqu'en v12.2, l'application était un agrégateur temps réel. En v12.5, elle acquiert un **cerveau autonome**.

#### Module analytics.py

Module entièrement autonome avec sa propre base SQLite `data/analytics.sqlite`. Jamais couplé à `predictor.py`. Sources en cascade :
1. `predictor.sqlite` (si disponible et intact)
2. `analytics.sqlite` (source primaire)
3. Buffer in-memory (fallback ultime)

#### Page AI Insight — Version initiale

Refonte complète avec timestamps UTC sur chaque bloc. Panneaux : Propagation par bande, DXCC actifs (2h), Calibration SPD, Solar/Geomag, DX Briefing narratif FR/EN.

#### Bug critique découvert en production

`history_maintenance_worker` wrappait `verify_predictions()` dans `except: logger.debug(...)` — une corruption SQLite (perte de courant SD card) échouait en silence depuis des semaines et gelait le panneau "fiabilité mesurée". Fix : toutes les erreurs de workers de fond loggées au niveau `WARNING` minimum.

---

### v12.2 — MSK144 & Satellites

**Date :** Septembre 2026

- **MSK144** : plage de détection corrigée (144 350–144 370 kHz)
- **PSK Reporter** : flux MQTT "MY SIGNAL" temps réel (qui vous reçoit, sans polling HTTP)
- **Satellites** : panneau de co-visibilité 100% local via sgp4 — deux satellites simultanément visibles depuis le QTH. Aucune dépendance externe contrairement à HamClock (hams.at)
- AO-92 / AO-109 : déorbitées 2024, TLE absents = comportement correct (non un bug)

---

### v12.1 — Beacons & Lightning

**Date :** Septembre 2026

- **Page Beacons** (`weather.html`) : panneau de réception des balises IARU R1, worker d'auto-update mensuel depuis dl0tud.tu-dresden.de
- **Basemap** : migration CARTO → Esri Dark Gray Canvas (CARTO requiert désormais des clés API). Ordre de tuiles `{z}/{y}/{x}`
- **Bug critique restauré** : `get_weather_alerts()` supprimée accidentellement par un `str_replace` mal calibré

---

### v11.x — Données & Infrastructure

**Date :** Août 2026

- **NOAA Kp** : fix du parseur — le endpoint retourne `[{"time_tag":..., "Kp":...}]` (JSON-of-objects). Retournait `None` silencieusement depuis des semaines
- **Blitzortung MQTT** : fix du format de topic (`blitzortung/1.1/s/p/e/#`, slash-separated) — CONNACK=0 mais aucune donnée
- **cty.dat longitude** : conversion systématique `lon = -raw_lon` (West-positive → East standard). Un conditionnel laissait les entités asiatiques en miroir dans l'Atlantique
- **Distances** : filtrage des distances impossibles (FT8 capé ~1 000 km, demi-circonférence = 20 037 km)
- **PSK Reporter MQTT** : topic `pskr/filter/v2/+/+/{MY_CALL}/+/#`, priorité MQTT avec fallback HTTP transparent

---

### v9.5 — Fondations & Roadmap

**Date :** Été 2026

Première version publiée avec un cockpit fonctionnel : carte 6m Leaflet temps réel, DX Feed, pavés de bandes HF/VHF, suivi satellitaire de base. La roadmap v9.5 posait les grandes ambitions qui structurent toutes les versions suivantes :

1. **Moteur prédictif** — scoring probabiliste bande/heure/saison → *réalisé en v13.0*
2. **Alertes push ntfy.sh** — notification mobile spot rare / ouverture 6m → *en cours*
3. **Mode Chasse DXCC** — croisement LoTW temps réel → *en cours*
4. **Timeline replay 24h** — scrubber sporadic-E heure par heure → *planifié*
5. **Stats WSJT-X** — distance max décodée par bande/heure → *planifié*

---

## 🧠 Page AI Insight — Architecture détaillée

La page `/ai-insight` est le cœur expérimental de Neural DX Watcher v13.0.

### Boucle fermée complète

```
Spots temps réel (Cluster DX telnet + WSJT-X UDP)
              │
              ▼
┌─────────────────────────────────────────────────────┐
│  §8 — PropagationFSM                                │
│  7 états × 5 bandes                                 │
│  IDLE→RISING→OPENING→STRONG→PEAK→DECLINING→CLOSED   │
│  Horodate début / pic / fin de chaque ouverture     │
└──────────────────────────┬──────────────────────────┘
                           │ événements
                           ▼
┌─────────────────────────────────────────────────────┐
│  §12 — Backtester                                   │
│  Rejoue l'historique SQLite                         │
│  Calcule ECE / Brier / F1                           │
└──────────────────────────┬──────────────────────────┘
                           │ métriques
                           ▼
┌─────────────────────────────────────────────────────┐
│  §13 — Optimizer                                    │
│  Grid search : distance_bonus, poids FT8, cap SPD   │
│  Sélectionne la config avec le meilleur ECE         │
└──────────────────────────┬──────────────────────────┘
                           │ meilleur candidat
                           ▼
┌─────────────────────────────────────────────────────┐
│  §14 + §15 — Models + QualityGate                   │
│  CANDIDATE → VALIDATED → ACTIVE → DEPRECATED        │
│  4 checks avant promotion :                         │
│    ✓ ECE < 0.20      ✓ F1 > 0.60                   │
│    ✓ N_preds > 10k   ✓ Drift < 5% vs modèle actif  │
│  Echec → candidat rejeté, ancien modèle conservé   │
└──────────────────────────┬──────────────────────────┘
                           │ config promue
                           ▼
┌─────────────────────────────────────────────────────┐
│  §14b — calculate_spd_score() — Scoring live        │
│  Lit dynamiquement active_model.config à chaque     │
│  appel — la config de cette nuit tourne dès 3h01    │
└──────────────────────────┬──────────────────────────┘
                           │
              ┌────────────┤
              ▼            ▼
┌──────────────────┐  ┌────────────────────────────────┐
│ §32 NightlyCycle │  │  §25 — DriftMonitor            │
│ Chaque nuit      │  │  Surveille la dérive ECE        │
│ 03:00 UTC        │  │  Alerte si dégradation          │
│ Teste 7j/14j/30j │  └──────────────┬─────────────────┘
│ → promeut meill. │                 │ signaux
└──────────────────┘                 ▼
                     ┌────────────────────────────────┐
                     │  §24 — Auto-Test               │
                     │  10 prédictions/heure          │
                     │  Valide vs spots réels reçus   │
                     │  score = 1 − âge_min/60        │
                     │  Alimente DriftMonitor en       │
                     │  continu                       │
                     └────────────────────────────────┘
```

### Ce qui est novateur

**1. Auto-calibration nocturne (NightlyCycle)**

Les paramètres de scoring SPD ne sont plus des constantes hardcodées. Chaque nuit à 3h UTC, le système rejoue 7, 14 et 30 jours d'historique, mesure objectivement quelle fenêtre prédit le mieux la propagation du lendemain, puis promeut automatiquement le meilleur modèle si les 4 checks passent.

**2. Versioning immuable avec rollback**

Chaque configuration testée est versionnée de façon permanente en SQLite (`model_versions`). Si une mauvaise promotion est détectée, le rollback est possible. Cycle `CANDIDATE → VALIDATED → ACTIVE → DEPRECATED`.

**3. FSM de propagation 7 états × 5 bandes**

`PropagationFSM` suit indépendamment 5 bandes à travers 7 états, horodate précisément chaque ouverture du début au pic à la fin. Données exploitables pour entraîner les prédictions suivantes.

**4. Auto-Test : feedback live en temps réel**

`adaptive/auto_test.py` émet 10 prédictions probabilistes par heure (1 FT8 par bande), les confronte aux spots réels dès qu'ils arrivent (fenêtre ±1h). Le match_score mesure la fraîcheur : spot à 2 min → score 0.97, spot à 55 min → score 0.08. Purge automatique des prédictions non validées de +24h.

**5. Scoring SPD dynamique (§14 Integration)**

`calculate_spd_score()` lit la config du modèle actif via `ModelRegistry.get_active_model()` à chaque appel. Boucle entièrement fermée : données → apprentissage → scoring → données.

### Pavés expérimentaux (v13.2)

Voir la section v13.2 pour les conditions et les limites. Résumé :

- **[EXPÉRIMENTAL]** Carte HF (taux de base, « Modèle HF non démontré »), Tendance HF par bande, Précision & calibration, Auto-Test.
- **Exploitable :** État des modules.

### Panneaux de la page AI Insight

| Panneau | Données | Rafraîchissement |
|---------|---------|-----------------|
| Propagation par bande | Spots 30 min, FSM states | 30s |
| Solar + Geomag | SFI/K/A NOAA | 5 min |
| DX Briefing (FR/EN) | Synthèse narrative automatique | 2 min |
| VOACAP HF | Probabilités circuit par bande/heure | Manuel |
| Calibration SPD | ECE/F1 du modèle actif | 5 min |
| FSM States | État temps réel par bande | 30s |
| Optimizer history | Runs, ECE, promotions | 1 min |
| Model versions | ACTIVE / CANDIDATE / DEPRECATED | 1 min |
| DriftMonitor | ECE glissant, alertes dérive | 1 min |
| 🔄 Auto-Test | Prédictions + validations live | 10s |

### Lire le widget Auto-Test

```
Prédictions : 11
  → 1 pari émis par bande à chaque heure UTC (10 bandes = 10 paris)
  → Purgés après 24h si aucun spot ne les valide

Validées : 5 (45%)
  → 5 bandes prédites ont reçu un vrai spot dans l'heure
  → Les 6 autres : bandes fermées (normal selon propagation du moment)

Score : 0.98
  → Fraîcheur moyenne des confirmations
  → 0.98 = spots arrivés quasi immédiatement après la prédiction
  → Score bas = bande ouverte tardivement dans l'heure (≈60 min)

Chaque validation alimente le DriftMonitor → NightlyCycle à 3h UTC.
```

### Modes radio supportés

| Mode | Fréquences clés | Couleur UI |
|------|-----------------|------------|
| FT8 | 14.074, 7.074, 50.313 MHz… | Violet `#a78bfa` |
| FT4 | 14.080, 7.047 MHz… | Rose `#ff00cc` |
| CW | Segments CW par bande | Jaune `#fbbf24` |
| SSB | Segments SSB par bande | Cyan `#22d3ee` |
| MSK144 | 144.360 MHz ±10 kHz | Cyan foncé |
| PSK31 | 14.070–14.071 MHz | Jaune-vert |
| RTTY | Segments RTTY par bande | Orange `#ff8800` |
| **JTTY** | **11 fréquences : 1.838–144.160 MHz** | **Orange `#ff9e2c`** |
| JT65 | Segments JT65 | Cyan |
| AM / FM | Segments AM/FM | Vert |

---

## 🚀 Déploiement

```bash
git clone https://github.com/F1SMV/Neural-DX-Watcher.git
cd Neural-DX-Watcher
./start.sh
```

> ⚠️ **Toujours utiliser `./start.sh`**, jamais `python3 webapp.py` directement.
> Le script active le venv (`venv/bin/python3`), vérifie les dépendances et gère le démarrage de l'application. Vérifier son comportement exact avant déploiement.

Mise à jour quotidienne des TLE (v14.1) : voir `deploy/README-omm-spacetrack.md` pour les identifiants Space-Track et la planification cron.

| URL | Page |
|-----|------|
| `http://<IP_DU_RASPBERRY>:8000` | Accueil + Cockpit 6m |
| `http://<IP_DU_RASPBERRY>:8000/ai-insight` | AI Insight Engine |
| `http://<IP_DU_RASPBERRY>:8000/satellites` | Suivi satellitaire |
| `http://<IP_DU_RASPBERRY>:8000/hunt` | Chasse DXCC |
| `http://<IP_DU_RASPBERRY>:8000/weather` | Météo + Balises + Foudre |

---

## 📡 APIs disponibles

### Spots & DX

| Endpoint | Description |
|----------|-------------|
| `GET /spots.json?band=6m&mode=FT8` | Spots filtrés par bande/mode |
| `GET /api/map/spots.json` | Spots géolocalisés pour carte |
| `GET /api/wsjtx/spots.json` | Décodages WSJT-X temps réel |
| `GET /api/weather/wspr.json` | Confirmation WSPR 2m |
| `GET /api/psk_reporter.json` | Réceptions PSK Reporter |

### Propagation & Solaire

| Endpoint | Description |
|----------|-------------|
| `GET /api/solar.json` | SFI/K/A + statut propagation |
| `GET /api/voacap.json` | Prédictions VOACAP par bande/zone |
| `GET /api/briefing.json?lang=fr` | DX Briefing narratif |

### Diagnostic et tendance (v13.2)

| Endpoint | Description |
|----------|-------------|
| `GET /api/insight/trend.json` | **[EXPÉRIMENTAL]** Tendance HF par bande : état, valeurs récente et de référence, écart, z, nombre de fenêtres par période |
| `GET /api/insight/diagnostic.json` | État de chaque module de la page AI Insight, avec cause probable et remède |

### Satellites (v13.3)

| Endpoint | Description |
|----------|-------------|
| `GET /api/satellites/covisibility/<norad>?locator=IO91` | Fenêtres 48 h de co-visibilité QTH ↔ locator |
| `GET /api/satellites/changes` | Ajouts / retraits de satellites non acquittés |
| `POST /api/satellites/changes/ack` | Acquitte les changements affichés |
| `GET /api/satellites/ham_radar` | Pavé radioamateur (v13.4) : satellites groupés par statut, sources et confirmation |
| `POST /api/satellites/config` | Activation des satellites suivis ; refus (HTTP 409) de tout satellite absent du cache TLE (v13.5) |

### Adaptive Insight Engine (introduit en v13.0)

| Endpoint | Description |
|----------|-------------|
| `GET /api/adaptive/fsm.json` | États FSM temps réel par bande |
| `GET /api/adaptive/events.json` | Historique des ouvertures détectées |
| `GET /api/adaptive/fsm_stats.json` | Statistiques globales FSM |
| `POST /api/adaptive/optimize.json` | Déclenche l'optimizer manuellement |
| `GET /api/adaptive/optimizer_runs.json` | Historique des runs |
| `GET /api/adaptive/models/active.json` | Modèle actif + config en cours |
| `GET /api/adaptive/models/candidates.json` | Candidats en attente de validation |
| `GET /api/adaptive/models/versions.json` | Toutes les versions |
| `GET /api/adaptive/qg/status.json` | QualityGate : seuils + statut |
| `POST /api/adaptive/qg/validate/<id>.json` | Validation manuelle d'un candidat |
| `GET /api/adaptive/nightly/latest.json` | Derniers runs NightlyCycle |
| `POST /api/adaptive/nightly/run.json` | Déclenche NightlyCycle manuellement |
| `GET /api/adaptive/autotest/stats.json` | Stats Auto-Test globales |
| `GET /api/adaptive/autotest/latest.json` | Dernières prédictions + validations |
| `POST /api/adaptive/autotest/predict.json` | Crée une prédiction manuelle |

---

## 📊 État du CDC — référence v13.0

**Référence documentée pour la v13.0 : 9 / 31 sections livrées · 69 / 69 tests.** Ces résultats ne constituent pas une nouvelle campagne de validation de la v13.1.

| Section | Feature | Status |
|---------|---------|--------|
| §8 | PropagationFSM | ✅ Live |
| §12 | Backtester | ✅ Live |
| §13 | Optimizer | ✅ Live |
| §14 | Models (versioning) | ✅ Live |
| §14b | Scoring dynamique | ✅ Live |
| §15 | QualityGate | ✅ Live |
| §24 | Auto-Test (feedback loop) | ✅ Live |
| §25 | DriftMonitor | ✅ Live |
| §32 | NightlyCycle | ✅ Live |
| §2 | Distribution (GitHub / Docker) | 🔜 |

---

## 🔭 Prochaines étapes

- **Alertes ntfy.sh** — notification mobile spot rare / ouverture 6m
- **Mode Chasse DXCC** — croisement LoTW temps réel, ne montrer que ce qui manque
- **Timeline replay 24h** — scrubber pour revoir une ouverture sporadic-E heure par heure
- **JTTY live** — suivi actif dès WSJT-X 3.2.0 release stable
- **§24b** — prédictions basées SFI + heure UTC

---

*Neural DX Watcher v14.1 — F1SMV — JN23 — La Seyne-sur-Mer, France*
* vous pouvez me contacter via X
* design F1SMV programmé par Claude Ai
*Historique initial rédigé pour les versions antérieures ; mise à jour documentaire : novembre 2026.*
