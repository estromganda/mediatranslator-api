# Media Translator api

Media translator est une api qui permet de traduire les videos d'une langue à une autre tout en concervant le son, le bruit ou la musique de fond. Il peut s'utiliser en l'hebergeant sur un serveur distant ou en utilisant son interface cli.

## Installations

Avant l'utilisant assusez-vous d'avoir installé [ffmpeg](https://www.ffmpeg.org/download.html)

```bash
git clone https://github.com/estromganda/mediatranslator-api.git
cd mediatranslator-api
cp exemple.env .env
uv sync
```

## Personnaliser les variavriable d'environnement
Voici un exemple de fichier .env expliqué
```bash
# Database config
APP_URL="http://localhost:8000" #
DMS="sqlite" # Le système de gestion de base de données. Autre valeur possible: mysql ou mariadb
DATABASE="storage/translator_api.sqlite" # Le nom de la base de donnée(si mysql ou mariadb) ou l'emplacement du fichier de base de donnée sqlite
DB_HOST="localhost"
DB_PORT = 3306
DB_USER="root"
DB_PASSWORD = ""
MAX_UPLOAD_SIZE=10485760

FFMPEG="ffmpeg" # L'emplacement du programme ffmpeg

# Transcription
WHISPER_MODEL=large # Le model whisper utiliser pour la transcription
TTS_DEVICE=cpu # remplacer par cuda si vous avez une GPU cuda
TTS_COMPUTE_TYPE=int8

# CI dessus les models de traduction et les commandes pour les generer
# M2M-100
# commande: ct2-transformers-converter --model facebook/m2m100_418M --output_dir models/m2m100_418
# TRANSLATION_MODEL_PATH="./models/m2m100-int8"
# TRANSLATION_DEVICE="auto"
# TRANSLATION_COMPUTE_TYPE="int8"
# TRANSLATION_TOKENIZER="facebook/m2m100_418M"

# Model m2m100_1.2B
# Commande: ct2-transformers-converter --model facebook/m2m100_1.2B  --output_dir models/m2m100_1.2B_fp16 --quantization float16
TRANSLATION_MODEL="./models/m2m100_1.2B_fp16"
TRANSLATION_TOKENIZER="facebook/m2m100_1.2B"
TRANSLATION_DEVICE="auto"

# TTS MODEL
# TTS_MODEL="kokoro"
TTS_MODEL="cpm"

# Vox cpm est utilisé pour convertir du texte en audio
CPM_MODELS="openbmb/VoxCPM2|openbmb/VoxCPM1.5|openbmb/MiniCPM4-0.5B"
CPM_MODEL="openbmb/VoxCPM2"

```

## Utilisation du CLI
```
source .venv/bin/activate
python cli.py --src /path/to/source/file.mp4 --dir /path/output/folder --src-lang video-lang --dest-lang dest-lang
```

#### Les parametres du CLI
- src: Le fichier à traduire
- dir: Le dossier dans lequel enregistrer la sortir de traduction
- src-lang: La langue du fichier à traduire
- dest-lang: La langue dans le lequel traduire la vidéo

Les parametre --src-lang et dest-lang peut prendre les valeurs suivantes

````python
suports_languages = [
    "ar",  # Arabe
    "zh",  # Chinois
    "en",  # Anglais
    "fr",  # Français
    "de",  # Allemand
    "hi",  # Hindi
    "id",  # Indonésien
    "it",  # Italien
    "ja",  # Japonais
    "ko",  # Coréen
    "ms",  # Malais
    "nl",  # Néerlandais
    "pl",  # Polonais
    "pt",  # Portugais
    "ru",  # Russe
    "es",  # Espagnol
    "th",  # Thaï
    "tr",  # Turc
    "vi",  # Vietnamien
]
````
