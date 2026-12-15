<div align="center">
  <img src="./assets/icon.png" alt="Forja VIP" width="128" height="128" />
  <h1>Forja VIP — فرجة VIP</h1>
  <p><strong>Application de bureau moderne pour regarder en streaming et télécharger gratuitement les films, séries, pièces de théâtre et documentaires marocains de Forja.ma en HD/Full HD.</strong></p>

  <p>
    <a href="./README.md">الدارجة المغربية</a> ·
    <a href="./README.ar.md">العربية</a> ·
    <strong>Français</strong> ·
    <a href="./README.en.md">English</a>
  </p>

  <p>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases/latest/download/ForjaVIP-Windows-x64.exe">
      <img src="https://img.shields.io/badge/Télécharger_pour_Windows-ForjaVIP_Windows_x64.exe-b814f5?style=for-the-badge&logo=windows&logoColor=white" alt="Télécharger pour Windows" />
    </a>
    <a href="https://github.com/abderrahmane-abt/ForjaVIP/releases">
      <img src="https://img.shields.io/badge/Toutes_les_versions-Releases-7c14e8?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Releases" />
    </a>
  </p>
</div>

---

## Qu'est-ce que Forja VIP ?

**Forja VIP** est une application de bureau rapide et élégante (Windows / Linux) conçue pour parcourir, **regarder en direct dans l'application** et **télécharger hors ligne** le catalogue public et gratuit de **[Forja.ma](https://forja.ma)** (plateforme VOD de la SNRT).

L'exécutable Windows (`.exe`) est **100 % autonome** avec **FFmpeg intégré** : aucune installation technique n'est requise.

---

## Démarrage rapide pour débutants (3 étapes)

1. **Téléchargez l'application :** Cliquez sur le bouton violet **Télécharger pour Windows** ci-dessus (ou allez sur **[Releases](https://github.com/abderrahmane-abt/ForjaVIP/releases)** et récupérez `ForjaVIP-Windows-x64.exe`).
2. **Lancez l'exécutable :** Double-cliquez sur `ForjaVIP-Windows-x64.exe`.
   > **Note Windows SmartScreen :** Lors du premier lancement, Windows peut afficher un écran d'avertissement car le logiciel est open-source et sans certificat commercial. Cliquez simplement sur **« Informations complémentaires » (More info)** puis **« Exécuter quand même » (Run anyway)**.
3. **Regardez ou téléchargez :**
   - Recherchez n'importe quel titre (y compris en darija marocaine comme `lalla mnana` ou `kabor`, ou collez directement un lien `forja.ma`).
   - Cliquez sur **Regarder** pour lancer le lecteur intégré, ou sur **Télécharger** pour sauvegarder un film ou toute une saison en `.mp4`.
   - Le menu latéral est fermé par défaut pour profiter d'un affichage cinéma plein écran ; ouvrez-le à tout moment via le bouton **☰** en haut.

---

## Fonctionnalités principales

- **Lecteur Cinéma intégré (HLS.js + MP4 hors ligne) :**
  - Streaming fluide des épisodes, films et **bandes-annonces officielles** sans lecteur externe.
  - Sélecteur de qualité en direct (`Auto`, `1080p`, `720p`, `360p`, `180p`), pistes de sous-titres et bouton *Épisode suivant*.
  - Raccourcis clavier : `Espace` (Lecture/Pause), `←`/`→` (±10 s), `↑`/`↓` (Volume), `M` (Muet), `F` (Plein écran), `Échap` (Fermer).
- **Bibliothèque hors ligne (Offline Library) :**
  - Analyse automatiquement votre dossier de téléchargement, génère des vignettes locales et lit vos fichiers `.mp4` + sous-titres `.srt` sans connexion Internet.
- **Moteur HLS natif multi-thread sans décalage audio (Zero-Drift) :**
  - Téléchargement parallèle rapide (2 à 16 connexions) **sans `yt-dlp`**.
  - Remuxage MP4 sans perte via FFmpeg (`-f hls -c copy -movflags +faststart`) garantissant **0 ms de décalage audio/vidéo**.
  - Téléchargement par lots (saison entière), Pause/Reprise, récupération après coupure, classement automatique `Série/Saison 01/S01E01.mp4`, et sous-titres (`AR`, `FR`, `EN`, `TZM`) intégrés + `.srt`.
- **Cache de lecture intelligent & Mode Wi-Fi lent (Nouveau v2.1) :**
  - **Sauvegarde locale des parties regardées :** Lorsqu'activé dans les Paramètres, chaque segment HLS visionné est enregistré sur votre disque (indépendamment des jetons expirés). Si vous revoyez un épisode plus tard, les parties déjà vues démarrent instantanément depuis le disque (même hors ligne) et seules les parties non vues sont chargées depuis Internet.
  - Choisissez librement le **dossier de cache** et une **limite de stockage** (ex. `10 Go`) au-delà de laquelle l'enregistrement s'arrête automatiquement (ou supprime les plus anciens en option avancée).
  - **Mode Wi-Fi lent (Anti-coupures) :** Activable en 1 clic dans le lecteur — démarrage rapide en basse qualité, tampon profond de 3 à 5 min, préchargement parallèle des segments suivants, renouvellement auto des jetons `403` et reconnexion automatique.
- **Interface VIP Néon Violet, trilingue & RTL :**
  - Disponible en **العربية** (par défaut avec RTL complet), **Français** et **English**.
  - Galerie photo du casting, cache local des affiches pour les connexions Wi-Fi lentes et recherche intelligente darija.
- **Paramètres sécurisés pour débutants :**
  - Seuls les 3 réglages essentiels sont affichés par défaut (dossier, qualité, langue) ; un interrupteur **Paramètres avancés** (désactivé par défaut avec bandeau d'avertissement et bouton de réinitialisation) protège les réglages techniques.

---

## Exécution depuis le code source (Développeurs)

```bash
git clone https://github.com/abderrahmane-abt/ForjaVIP.git
cd ForjaVIP
pip install -r requirements.txt

# Lancer l'application de bureau
python app.py

# Utiliser l'interface en ligne de commande (CLI)
python cli.py --search "lalla mnana"
python cli.py --slug dar-al-warata --episodes 1-3 --quality 720

# Compiler l'exécutable autonome avec FFmpeg intégré
pip install -r requirements-build.txt
python build.py
```

- **Mode Web / Hébergement public :** Prêt pour GitHub Pages + VPS Docker (voir [`HOSTING.md`](./HOSTING.md)).
- **Mode de secours (Fallback) :** Le dossier [`fallback/`](./fallback) inclut une extension Chrome de secours utilisable avec `cli.py --url`.

---

## Avertissement & Licence

**Forja.ma** est une plateforme publique gratuite opérée par la SNRT. Cet outil est destiné uniquement à un usage personnel pour le visionnage hors ligne de contenus publics gratuits.

Licence **MIT** — voir [`LICENSE`](./LICENSE).

<p align="center">
  Made with ♥ by <strong>Moorix101</strong>
</p>
