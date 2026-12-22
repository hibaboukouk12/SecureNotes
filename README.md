# SecureNotes — Crypto Fails

Projet 2 du module *Développement d'applications sécurisées avec Python* (GDNC2, ENSA Fès, 2026-2027).
Encadrant : M. Mohammed AIRAJ — Réalisé par Fat et Hiba.

SecureNotes est une petite application de notes chiffrées (en ligne de commande) qui commet
volontairement **trois erreurs cryptographiques classiques** (plus une quatrième, facultative),
montre leur impact avec de vraies attaques, puis les corrige.

> ⚠️ Projet pédagogique. Le mode `vulnerable` contient des failles volontaires : ne jamais l'utiliser en production.

## Les erreurs et leurs corrections

| Réf. | Erreur (mode `vulnerable`) | Correction (mode `secure`) | Responsable |
|---|---|---|---|
| C1 | Image chiffrée en AES-**ECB** : les motifs restent visibles | AES-**GCM** avec nonce unique | Fat |
| C2 | Token de réinitialisation généré avec `random` (graine = heure) | `secrets.token_urlsafe(32)` | Hiba |
| C3 | Clé de chiffrement codée en dur, identique pour tous | Clé maître en variable d'environnement + clé dérivée par utilisateur (HKDF) | Hiba |
| C4 (facultatif) | Nonce AES-GCM **réutilisé** pour toutes les notes | Nonce aléatoire neuf à chaque note | Hiba |

Les mots de passe des comptes sont stockés correctement (sel + PBKDF2-HMAC-SHA256),
pour que les seules erreurs du projet soient celles ci-dessus.

## Structure

```
SecureNotes/
├── app/                  # l'application (menu en ligne de commande)
│   ├── main.py           #   menu : inscription, connexion, notes, mot de passe oublié
│   ├── users.py          #   comptes et réinitialisation du mot de passe
│   ├── notes.py          #   ajout / lecture des notes chiffrées
│   ├── database.py       #   base SQLite
│   └── config.py         #   choix du mode (vulnerable / secure)
├── crypto/
│   ├── ecb.py, gcm.py    #   C1 : AES-ECB et AES-GCM (images)
│   ├── tokens.py         #   C2 : random vs secrets
│   ├── keys.py           #   C3 : clé en dur vs clé par utilisateur
│   └── notes_crypto.py   #   C4 : nonce fixe vs nonce aléatoire
├── attacks/              # attaques exécutables (C2, C3, C4)
├── demonstrations/       # démos d'images (C1) et scripts de démonstration
├── images/               # images originale / ECB / GCM
├── test_ecb.py, test_gcm.py
├── requirements.txt
└── README.md
```

## Installation

Python 3.10 ou plus récent.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Toutes les commandes se lancent **depuis la racine du projet**.

## Les deux modes

Le mode se choisit avec la variable d'environnement `SECURENOTES_MODE` :

| Valeur | Effet |
|---|---|
| `vulnerable` | Les erreurs C2, C3 et C4 sont actives |
| `secure` (défaut) | Les corrections sont actives |

Chaque mode a sa propre base (`securenotes_vulnerable.db`, `securenotes_secure.db`).
Le mode `secure` a besoin d'une clé maître dans `SECRET_KEY` (voir ci-dessous).

## Lancer les démonstrations (C2, C3, C4)

### 1. Mode vulnérable : les attaques réussissent

```powershell
Remove-Item securenotes_*.db -ErrorAction SilentlyContinue
$env:SECURENOTES_MODE="vulnerable"
python -m attacks.seed_data
python -m attacks.c3_attack_decrypt
python -m attacks.c2_attack_reset
python -m attacks.c4_attack_nonce
```

Résultats attendus :
- **C3** : la clé est lue dans `crypto/keys.py` et les notes de tous les utilisateurs sont déchiffrées.
- **C2** : `ATTAQUE REUSSIE` — le compte `victime` est volé sans lire son email.
- **C4** : `meme nonce que le pirate : True`, les notes des autres sont retrouvées sans la clé.

### 2. Mode corrigé : les mêmes attaques échouent

```powershell
$env:SECRET_KEY = python -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"
Remove-Item securenotes_*.db -ErrorAction SilentlyContinue
$env:SECURENOTES_MODE="secure"
python -m attacks.seed_data
python -m attacks.c3_attack_decrypt
python -m attacks.c2_attack_reset
python -m attacks.c4_attack_nonce
```

Résultats attendus :
- **C3** : `dechiffrement IMPOSSIBLE avec cette cle.`
- **C2** : `ATTAQUE ECHOUEE`
- **C4** : `meme nonce que le pirate : False` et des octets illisibles.

Vérifier la clé : `$env:SECRET_KEY.Length` doit afficher `44`.
Les variables d'environnement disparaissent à la fermeture du terminal.

### 3. Utiliser l'application à la main

```powershell
python -m app.main
```

## C1 : démonstration ECB / GCM sur image

```powershell
python -m demonstrations.create_image
python -m demonstrations.encrypt_image_ecb
python -m demonstrations.encrypt_image_gcm
python -m pytest -q test_ecb.py test_gcm.py
```

Résultat : en ECB, 33 blocs différents sur 4096 (le motif reste visible) ;
en GCM, 4096 blocs différents sur 4096 (aucun motif).
Les images sont écrites dans `images/`.

## Sécurité du dépôt

- Ne **jamais** versionner `SECRET_KEY`, un fichier `.env` ni les bases `*.db`.
- Ne pas envoyer les dossiers `.venv` / `.venv-1`.

Fichier `.gitignore` conseillé :

```
.venv/
.venv-1/
__pycache__/
*.pyc
.pytest_cache/
.env
*.db
```

## Limites connues

- Application en ligne de commande (pas d'interface graphique) : le sujet ne l'exige pas.
- En mode `secure`, la constante `HARDCODED_KEY` reste dans `crypto/keys.py` car les deux modes
  cohabitent dans le même code ; elle n'est plus utilisée. Dans la version corrigée finale, cette ligne est supprimée.
- L'email de réinitialisation est simulé (affiché dans le terminal).
