# Basic Python Decryption Toolkit

A modular Python project for experimenting with basic encryption, decryption techniques, candidate generation, pattern/score evaluation, and reporting.

## Project Structure

Based on the archive layout:

- `core/`: Candidate generation (`candidatos.py`), pattern checks (`patrones.py`), scoring (`puntuacion.py`), and report formatting (`reporte.py`).
- `metodos/`: Decryption and attack modules, including dictionary attacks (`ataque_diccionario.py`), custom/homegrown methods (`caseros.py`), classical ciphers (`clasicos.py`), and symmetric ciphers (`simetricos.py`).
- `dics/`: Wordlists and candidate keys (`words_en.txt`, `claves_candidatas.txt`).
- `muestras/`: Sample input files (`entrada.txt`).
- Root scripts: `Encrypt.py`, `fuerzabruta.py`, `test.py`, `textos2.py`, and `simetricos_lab.py` (currently empty in the archive).

## Download & Setup

### Option 1: Clone from GitHub

```bash
git clone <YOUR_REPOSITORY_URL>
cd <YOUR_REPO_FOLDER>/Try

### Option 2: Download ZIP

1. Download the repository ZIP (or release archive) from GitHub.
2. Extract the archive so the project folder is in your working directory.
3. Open a terminal inside the project directory.

### Requirements

- Python 3.11+ (compiled bytecode in the archive targets CPython 3.11).
- Install any external packages if required by your local modules (none are listed in the archive; add a `requirements.txt` if needed).

## Usage

Run the included scripts from the project directory (adjust commands if your scripts expect CLI arguments or config edits):

```bash
# Encryption helper
python Encrypt.py

# Brute-force routine
python fuerzabruta.py

# Test / evaluation runner
python test.py
