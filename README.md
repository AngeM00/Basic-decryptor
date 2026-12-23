# Basic-decryptor

A modular Python toolkit for experimenting with basic encryption, classical/custom decryption routines, brute-force and dictionary testing, candidate evaluation, and reporting.

## Table of Contents

- [Project Structure & Folder Roles](#project-structure--folder-roles)
- [Download & Setup](#download--setup)
- [Usage](#usage)
- [Adding Data (Keys, Wordlists & Samples)](#adding-data-keys-wordlists--samples)
- [Limitations When Moving to Symmetric Ciphers](#limitations-when-moving-to-symmetric-ciphers)
- [Repository Hygiene](#repository-hygiene)
- [License](#license)
- [Disclaimer](#disclaimer)

## Project Structure & Folder Roles

```text
Basic-decryptor/
├── core/
│   ├── candidatos.py
│   ├── patrones.py
│   ├── puntuacion.py
│   └── reporte.py
├── dics/
│   ├── claves_candidatas.txt
│   └── words_en.txt
├── metodos/
│   ├── ataque_diccionario.py
│   ├── base128.py
│   ├── caseros.py
│   ├── clasicos.py
│   └── simetricos.py
├── muestras/
│   └── entrada.txt
├── Encrypt.py
├── fuerzabruta.py
├── test.py
├── LICENSE
└── README.md
```

- **`core/` (Evaluation & reporting pipeline):** Holds the shared building blocks used across attacks rather than cipher-specific logic:
  - `candidatos.py`: Generates or prepares candidate keys/plaintexts.
  - `patrones.py`: Unescapes/decodes inputs (URL/HTML, Base64, hex), detects possible Base128 patterns (including printable Unicode variants), computes byte entropy, checks 8/16-byte alignment and OpenSSL `Salted__` headers (`PistasEntrada`).
  - `puntuacion.py`: Scores hypotheses (`evaluar_texto`) and defines `CandidatoResultado`.
  - `reporte.py`: Formats input inspection summaries (including the `b128` flag), candidate tables, and final verdict boxes.
- **`metodos/` (Decryption & attack strategies):** Separates decryption approaches by paradigm:
  - `ataque_diccionario.py`: Tests candidates against wordlists or key lists.
  - `caseros.py`: Custom, ad-hoc, or educational encodings/ciphers.
  - `clasicos.py`: Traditional ciphers (e.g., shifts, substitutions, or historical schemes).
  - `simetricos.py`: Symmetric cipher trials via `pycryptodome` (`rc4`, `aes-128-cbc-sha256`, `aes-256-cbc-openssl` with MD5 `EVP_BytesToKey`, `des-ecb-md5`, and `3des-ecb-sha256`), filtered with `evaluar_texto`.
  - `base128.py`: Heuristic detection and 7-bit -> 8-bit decoding for Base128 (supports both printable Unicode alphabets and standard 7-bit ASCII masking), validated against `dics/words_en.txt`.
- **`dics/` (Input corpora & key material):** External text assets consumed by attacks:
  - `claves_candidatas.txt`: Targeted passwords, passphrases, or candidate keys.
  - `words_en.txt`: English wordlist for dictionary checks and plausibility filtering.
- **`muestras/` (Test fixtures):** Sample ciphertext/input files (such as `entrada.txt`) for repeatable runs.
- **Root scripts:** Entry points and runners (`Encrypt.py`, `fuerzabruta.py`, `test.py`). Note: earlier archive snapshots also referenced `textos2.py` and `simetricos_lab.py`, which are not present in the current workspace tree.

## Download & Setup

### Option 1: Clone from GitHub

```bash
git clone <YOUR_REPOSITORY_URL>
cd Basic-decryptor
```

### Option 2: Download ZIP

1. On GitHub, click **Code > Download ZIP**.
2. Extract the archive so `Basic-decryptor/` is in your working directory.
3. Open a terminal inside `Basic-decryptor/`.

### Requirements

- **Python 3.11+** (bytecode artifacts from earlier runs target CPython 3.11).
- No third-party packages are guaranteed by the repository layout; if you add external crypto libraries later, document them in a `requirements.txt`.

## Usage

Run `test.py` from the repository root (`Basic-decryptor/`):

```bash
# Default pipeline using muestras/entrada.txt and dics/claves_candidatas.txt
python test.py

# Custom input file and bounded brute-force fallback (capped at 25,000 keys)
python test.py --archivo muestras/otra.txt --bruta-claves 4
```

Available _flags_ in test.py:

**--archivo:** Path to the input text file (default: muestras/entrada.txt).

**--claves-archivo:** Path to candidate keys file (default: dics/claves_candidatas.txt).

**--claves:** Inline fallback keys (default: abc, 1234, admin, password, secret).

**--bruta-claves:** Max length for bounded brute-force over DESCIFRADORES_CASEROS (0 = disabled).

Pipeline order in `test.py`: **patterns → Base128 pre-stage (validated against `words_en.txt`) → classics / 1-byte XOR → dictionary (`DESCIFRADORES_CASEROS`) → symmetric ciphers → optional bounded brute-force**.

## Adding Data (Keys, Wordlists & Samples)

### 1. Candidate keys (`dics/claves_candidatas.txt`)

- Add **one candidate key or passphrase per line** (UTF-8, no extra surrounding quotes unless the key itself contains them).
- Keep entries focused (domain terms, variations, dates, defaults). Massive lists slow down `fuerzabruta.py` and `ataque_diccionario.py` quickly.
- Avoid committing real production secrets, API tokens, or personal passwords.

### 2. Dictionary words (`dics/words_en.txt`)

- Store **one normalized token per line** (typically lowercase ASCII words without punctuation).
- If you add another language, keep it in a separate file (e.g., `dics/words_es.txt`) rather than mixing languages into `words_en.txt`, which can skew `puntuacion.py`.

### 3. Sample inputs (`muestras/`)

- Drop new ciphertext fixtures alongside `muestras/entrada.txt` and reference them from your test runner or script config.
- Record the encoding/format (plain text, hex, Base64) in a comment or note so you do not confuse raw bytes with printable text.

## Limitations When Moving to Symmetric Ciphers

Transitioning from classical/custom ciphers and basic brute-force/dictionary scripts to modern symmetric ciphers (such as AES or ChaCha20) introduces hard constraints that this toolkit is not designed to bypass:

- **Keyspace size & brute-force infeasibility:** Classical keyspaces are tiny; modern 128- or 256-bit symmetric keys cannot be exhaustively searched with `fuerzabruta.py`.
- **Lack of statistical "plaintext" signal:** Proper symmetric ciphertext is indistinguishable from uniform random bytes. Wordlists (`words_en.txt`) and heuristic scoring (`puntuacion.py`) cannot tell if a wrong key was tried unless you have an explicit format/MAC check.
- **Bytes vs. text & encoding mismatches:** `dics/*.txt` and `muestras/entrada.txt` assume text workflows; symmetric primitives operate on raw bytes, nonces/IVs, padding (e.g., PKCS#7), and authenticated tags (AEAD). Missing or wrong nonces/IVs break decryption completely.
- **Key derivation & mode requirements:** Passwords in `claves_candidatas.txt` are not directly usable as raw AES keys without a KDF (e.g., PBKDF2, scrypt, Argon2) and salt, and ECB/unauthenticated modes leak structure or allow tampering.
- **Scope of this project:** Treat `metodos/simetricos.py` as a learning/lab module—for real applications, use vetted standard libraries and authenticated encryption rather than custom heuristics.

## Repository Hygiene

Before committing changes, ensure `.gitignore` excludes generated artifacts visible in your editor:

```gitignore
__pycache__/
*.py[cod]
.vscode/
```

## License

See the `LICENSE` file in the repository root.

## Disclaimer

For educational, research, and authorized testing purposes only.
