# Lettera72

> Compositore di testo monospazio **giustificato a colonna fissa**, per scrivere email in testo semplice tipograficamente pulite — l'opzione che The Bat! aveva e che a Gmail manca.

![Platform](https://img.shields.io/badge/macOS-11%2B-000000?logo=apple&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

App nativa Cocoa/AppKit (PyObjC, bundle `.app` via py2app). Si incolla un testo
a sinistra; a destra appare giustificato a 70–80 colonne in carattere a
spaziatura fissa. Si copia e si incolla nella mail: resta allineato.

---

## Funzioni

- **Giustificazione** a larghezza fissa regolabile (20–120 colonne, default 72).
- **Citazione `>`**: per le risposte; la giustificazione usa la larghezza
  ridotta `W − len("> ")`, così la riga totale resta esatta a `W`.
- **Spezza parole lunghe**: frammenta i token più lunghi della colonna (URL);
  spento di default.
- **Apri / Salva** file di testo; **Copia** negli appunti; menu Modifica
  completo (⌘C/V/X/A/Z).

---

## Architettura

```
Lettera72/
├── giustifica.py     # SOLUTORE: logica pura, nessuna dipendenza da AppKit.
│                     # Identico alla versione Linux; testabile in isolamento.
├── app.py            # POST-PROCESSORE: GUI Cocoa/AppKit, AppDelegate pattern.
├── setup.py          # configurazione py2app
├── build.sh          # build standalone (venv + py2app)
├── requirements.txt  # pyobjc-core, pyobjc-framework-Cocoa, py2app
├── README.md  ·  LICENSE  ·  .gitignore
└── assets/
    ├── icon.svg          # sorgente vettoriale 1024x1024 (squircle)
    ├── icon.icns         # icona compilata (riferita da setup.py)
    └── icon.iconset/     # 10 PNG canoniche Apple (16…512@2x)
```

`giustifica.py` non sa nulla di finestre: è *lo stesso file* della versione
GTK4 per Linux. Solo `app.py` cambia tra le piattaforme — il motore è
invariante rispetto al toolkit grafico, come un solutore CFD lo è rispetto al
viewer dei risultati.

---

## Requisiti

- macOS 11 (Big Sur) o successivo
- Python 3.9+ (consigliato python.org o Homebrew)

---

## Fase 1 — Far girare l'app dai sorgenti (verifica)

Questo passaggio prova che il codice funziona, **prima** di impacchettarlo: se
qualcosa non va, l'errore è qui, non nel bundle. Stessa logica del collaudo del
solutore prima del post-processing.

```bash
cd Lettera72
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Deve aprirsi la finestra a due pannelli. In sviluppo (senza bundle) la voce
*Informazioni* mostra i dati di Python: è normale, nel bundle mostrerà
"B. Raucci". Per chiudere, chiudi la finestra; poi `deactivate`.

Validazione del solutore, anche senza GUI:

```bash
python3 giustifica.py --test
```

---

## Fase 2 — Costruire il bundle .app

```bash
./build.sh
open dist/Lettera72.app          # avvio; oppure trascina in /Applications
```

`build.sh` crea un virtualenv pulito, aggiorna gli strumenti, cancella
`build/` e `dist/`, e produce **`dist/Lettera72.app`** in modalità standalone.
Per rigenerare l'icona dal sorgente sul Mac: `iconutil -c icns
assets/icon.iconset -o assets/icon.icns`.

---

## Note sulla distribuzione e diagnosi

- **Crash al lancio del bundle.** Non fare doppio clic: esegui dal Terminale il
  binario interno per leggere il traceback Python —
  `./dist/Lettera72.app/Contents/MacOS/Lettera72`.
- **Gatekeeper.** App non firmata: alla prima apertura *clic destro → Apri*.
  Per una distribuzione "pulita" servirebbero Developer ID + notarizzazione,
  fuori scope.
- **iCloud + build.** Non costruire dentro una cartella sincronizzata con
  iCloud Drive: sposta il progetto in una cartella locale, altrimenti py2app
  può produrre bundle corrotti.
- **Cache icone.** Se l'icona non si aggiorna dopo una ricostruzione:
  `killall Dock`.
- **py2app e versione di Python.** Se `build.sh` fallisce in fase di build, di
  norma è incompatibilità tra py2app e una versione di Python troppo recente:
  usa un Python supportato (es. l'ultimo stabile python.org) nel virtualenv.

---

## Licenza

MIT — vedi [`LICENSE`](LICENSE). Autore: **B. Raucci** — <https://github.com/braucci>
