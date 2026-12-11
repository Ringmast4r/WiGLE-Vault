<p align="center">
  <img src="docs/media/hero.webp" width="100%" alt="WiGLE Vault: a black top hat with red satin bands turning in front of a round steel vault door whose brass handwheel turns, while sheets of CSV fly in from both sides">
</p>

<p align="center"><b>RINGMAST4R</b>&nbsp;&nbsp;·&nbsp;&nbsp;OPEN SOURCE, MIT&nbsp;&nbsp;·&nbsp;&nbsp;ONE FILE, 225 LINES&nbsp;&nbsp;·&nbsp;&nbsp;ONE LIBRARY</p>

<p align="center">
<a href="https://github.com/Ringmast4r/WiGLE-Vault/releases/latest"><img src="https://img.shields.io/github/v/release/Ringmast4r/WiGLE-Vault?style=for-the-badge&label=Release&color=5C227A&labelColor=000000" alt="Latest release"></a>
<a href="#-quick_start"><img src="https://img.shields.io/badge/Python-3.6%2B-000000?style=for-the-badge&logo=python&logoColor=white&labelColor=000000" alt="Python 3.6 or newer"></a>
<a href="#-quick_start"><img src="https://img.shields.io/badge/Runs_on-Windows_%C2%B7_macOS_%C2%B7_Linux-5C227A?style=for-the-badge&labelColor=000000" alt="Runs on Windows, macOS and Linux"></a>
<a href="#-tech_stack---full"><img src="https://img.shields.io/badge/Needs-requests,_nothing_else-000000?style=for-the-badge&labelColor=000000" alt="Needs the requests library and nothing else"></a>
<a href="#-what_it_does"><img src="https://img.shields.io/badge/WiGLE_API-v2,_read_only-5C227A?style=for-the-badge&labelColor=000000" alt="WiGLE API v2, read only"></a>
<a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-000000?style=for-the-badge&labelColor=000000" alt="MIT licence"></a>
</p>

<p align="center">
<a href="https://github.com/Ringmast4r/WiGLE-Vault/stargazers"><img src="https://img.shields.io/github/stars/Ringmast4r/WiGLE-Vault?style=flat-square&color=5C227A&labelColor=000000" alt="Stars"></a>
<a href="https://github.com/Ringmast4r/WiGLE-Vault/network/members"><img src="https://img.shields.io/github/forks/Ringmast4r/WiGLE-Vault?style=flat-square&color=5C227A&labelColor=000000" alt="Forks"></a>
<a href="https://github.com/Ringmast4r/WiGLE-Vault/releases"><img src="https://img.shields.io/github/downloads/Ringmast4r/WiGLE-Vault/total?style=flat-square&color=5C227A&labelColor=000000&label=downloads" alt="Release downloads"></a>
<a href="https://github.com/Ringmast4r/WiGLE-Vault/commits/main"><img src="https://img.shields.io/github/last-commit/Ringmast4r/WiGLE-Vault?style=flat-square&color=5C227A&labelColor=000000" alt="Last commit"></a>
</p>

<br>

## `> what_is_this`

```bash
you@wardriver:~$ cat wigle-vault.txt

  NAME:      WiGLE Vault
  DOES:      downloads every file you have uploaded to WiGLE, as CSV, in one run
  READS:     your upload list and each upload's CSV, from api.wigle.net (API v2)
  KEEPS:     one <transaction id>.csv per upload, in a folder named vault
  NEEDS:     your WiGLE API token. On Windows, nothing to install
  STATUS:    [ v1.1.0 - WINDOWS PROGRAM, MACOS RUNNER, PYTHON SCRIPT ]
```

WiGLE keeps every wardrive you upload. WiGLE Vault brings all of them back to your own disk: it asks the WiGLE API for your upload list, then saves each upload as a CSV. Run it again a month later and it fetches only what you have uploaded since.

It is one Python file you can read in a few minutes. It talks to WiGLE and to nothing else.

`Cross-platform` [`Python`](https://www.python.org/) [`WiGLE`](https://wigle.net/) `Backup` - Download all your WiGLE wardriving data in one command.

<br>

## `> screens`

<p align="center"><img src="docs/media/demo.webp" width="100%" alt="WiGLE Vault in use: the script asks for the token, lists 14 uploads, skips the 4 already in the vault, downloads the other 10 one by one with their sizes, and prints the final tally"></p>

<sub>The script's own output, replayed at the speed it was printed: <code>wigle_vault.py</code> 1.0.0 on Windows with Python 3.13. It ran against a stand-in for the WiGLE API on the same computer, so the 14 uploads, their ids and their sizes are made up, and 4 of them were put in the vault beforehand so the skip shows. The pasted token is shown as dots. No WiGLE account was used. The stand-in and the recorder are in <a href="tools/readme">tools/readme</a>.</sub>

<br>

## `> what_it_does`

<p align="center"><img src="docs/media/tile-all.webp" width="100%" alt="Every upload, one command: asks WiGLE for your upload list 100 entries a page and saves each upload as a CSV in a vault folder, with a tally at the end"></p>
<p align="center"><img src="docs/media/tile-resume.webp" width="100%" alt="A second run gets only what is missing: files already in the vault are skipped and counted"></p>
<p align="center"><img src="docs/media/tile-big.webp" width="100%" alt="Built for the long drives: each CSV is streamed to disk in 8,192-byte pieces with a ten minute timeout; a 113.23 MB file in the recording"></p>
<p align="center"><img src="docs/media/tile-token.webp" width="100%" alt="Your token goes to WiGLE, nowhere else: two addresses on api.wigle.net over HTTPS, GET only; the recording's 11 requests were all GET"></p>
<p align="center"><img src="docs/media/tile-ways.webp" width="100%" alt="Windows, macOS, Linux: a Windows zip with the program inside, a one-file macOS runner, or the Python script itself"></p>

<br>

## `> quick_start`

You need a WiGLE account and its API token ([how to get it](#-get_your_token)). Then pick one:

| You have | Get | Do |
|:--|:--|:--|
| **Windows**, no Python | `WiGLE-Vault-Windows-v1.1.0.zip` from the [latest release](https://github.com/Ringmast4r/WiGLE-Vault/releases/latest) | Unzip it, double-click `RUN_ME.bat`, paste your token, press Enter |
| **macOS** with Python 3 | `wigle-vault-mac.sh` from the [latest release](https://github.com/Ringmast4r/WiGLE-Vault/releases/latest) | In Terminal: `bash ~/Downloads/wigle-vault-mac.sh`, paste your token, press Enter |
| **Python 3.6 or newer**, any system | this repository | The four lines below |

```bash
git clone https://github.com/Ringmast4r/WiGLE-Vault.git
cd WiGLE-Vault
pip install -r requirements.txt
python wigle_vault.py
```

Your CSVs land in a folder named `vault`, made where you ran it.

- **The Windows zip** holds `WiGLE-Vault.exe` (the script and Python packed into one 13 MB program), `RUN_ME.bat` (starts it and keeps the window open at the end) and two help files. The program is not code-signed, so Windows or your antivirus may ask before running it; the source it was built from is `wigle_vault.py` in this repository.
- **The macOS runner** checks that Python 3 is there (and points you to python.org if it is not), installs `requests` for your user if it is missing, downloads `wigle_vault.py` from this repository if it is not beside it, and runs it.
- **On Windows with Python**, `RUN.bat` in this repository does `python wigle_vault.py` and keeps the window open.

<br>

## `> get_your_token`

1. Sign in at <https://wigle.net/account>.
2. Click **Show my token**.
3. Copy the value labelled **Encoded for use**.
4. Paste it when the script asks.

The token is the key to your WiGLE account's API. Do not post it, and do not commit it: this repository's `.gitignore` already leaves out `token.txt`, `*.token` and `credentials.txt` in case you keep one beside the script.

<br>

## `> usage`

```bash
python wigle_vault.py                      # asks for the token, saves to ./vault
python wigle_vault.py <token>              # no question asked
python wigle_vault.py <token> <folder>     # saves to a folder of your choice
```

Pasting the token at the prompt keeps it out of your shell's history. A token given on the command line is stored there by most shells.

**What you get**

```
vault/
├── 20251018-00417.csv      one file per upload, named by WiGLE's transaction id
├── 20251011-00392.csv
└── ...
```

Each file is what WiGLE's `file/csv` call returns for that upload, saved as it arrives. The tally at the end counts uploads found, files downloaded, files skipped, any that failed, and the size of the vault.

**Good to know**

| | |
|:--|:--|
| **Running it again** | Safe at any time. Files already in the vault are skipped, so only new uploads are fetched. |
| **A run that stopped mid-file** | The script decides by file name, not by size. The file it was writing when it stopped (power cut, closed window, a `Failed` line) is still in the vault, shorter than it should be, and the next run would skip it. Delete that one file, then run again. |
| **Pace** | It waits half a second after every download, to go easy on WiGLE's servers. A hundred new uploads take at least 50 seconds of waiting plus the downloads themselves. |
| **Big files** | Streamed to disk in 8,192-byte pieces. A file is given up on only after the connection has been silent for ten minutes. |
| **The version it prints** | `Version 1.0.0`. The script is the same one that was tagged 1.0.0; release 1.1.0 added the Windows program and the macOS runner around it. |

<br>

## `> architecture`

```mermaid
%%{init: {'theme': 'dark', 'themeVariables': {'primaryColor': '#2a1040', 'primaryBorderColor': '#b27bff', 'primaryTextColor': '#ffffff', 'lineColor': '#b27bff', 'secondaryColor': '#5C227A', 'tertiaryColor': '#0b0810', 'fontFamily': 'monospace'}}}%%
flowchart LR
    T([your token]) --> S[wigle_vault.py]
    S -- "GET file/transactions<br>100 a page" --> W[(api.wigle.net)]
    W -- "upload list" --> S
    S --> Q{"already in<br>the vault?"}
    Q -- yes --> K[skip it,<br>count it]
    Q -- no --> D["GET file/csv/(id)<br>streamed, 8,192 bytes at a time"]
    D --> V[("vault/(id).csv")]
    K --> R[tally]
    V --> R
```

1. The token comes from the prompt or the command line and is put in an `Authorization: Basic` header. It is not saved anywhere.
2. The script asks `https://api.wigle.net/api/v2/file/transactions` for your uploads, 100 at a time, until a page comes back short or empty.
3. For each upload it takes the transaction id and looks for `<id>.csv` in the vault. If the file is there, it is skipped and counted.
4. If not, it asks `https://api.wigle.net/api/v2/file/csv/<id>` and writes the answer to disk as it arrives, then waits half a second.
5. A download that fails is reported on its line and counted; the run carries on with the next upload.
6. A wrong token (HTTP 401 on the list) stops the run with the steps for getting the right one.

<br>

## `> tech_stack --full`

| Layer | What is used | What it does here |
|:--|:--|:--|
| Language | [`Python`](https://www.python.org/) 3.6 or newer (the recording above ran on 3.13.17) | One file, `wigle_vault.py`, 225 lines. Standard library apart from one import. |
| HTTP | [`requests`](https://requests.readthedocs.io/) 2.25.0 or newer (`requirements.txt`) | Two `GET` calls with an `Authorization: Basic <token>` header and a `WiGLE-Vault/1.0.0` user agent. The list call waits up to 30 s; the CSV call uses `stream=True` and `timeout=600`. |
| API | [`WiGLE`](https://api.wigle.net/) API v2: `/api/v2/file/transactions`, `/api/v2/file/csv/{transid}` | The list of your uploads (`pagestart`, `pageend`, 100 a page) and one upload as CSV. Read only: nothing is uploaded, changed or deleted. |
| Storage | Plain files | `vault/<transid>.csv`, written in 8,192-byte pieces. No database, no settings file, no token file. |
| Console | `sys.stdout.reconfigure(encoding='utf-8')` on Windows | So the progress marks print in a Windows console. |
| Windows program | [`PyInstaller`](https://pyinstaller.org/), `--onefile --console` (`WiGLE-Vault.spec`, `BUILD_INSTRUCTIONS.md`) | Packs the script and Python into `WiGLE-Vault.exe`, about 13 MB, not code-signed. |
| macOS runner | `bash`, `wigle-vault-mac.sh` | Checks Python 3, installs `requests`, fetches the script, runs it, keeps the window open. |
| README media | [`three.js`](https://threejs.org/) r180 (in `tools/readme/vendor`), [`Playwright`](https://playwright.dev/python/) 1.60.0 with headless Chromium, `Pillow` 13.0.0, `NumPy` 2.4.4 | The hero (`hero.js`, `render_hero.py`), the tiles and foot strip (`tiles.html`, `capture_tiles.py`), and the recording (`standin.py`, `record_run.py`, `demo.html`, `render_demo.py`). How to rebuild: [tools/readme](tools/readme). |

**Important files**

| File | What it is |
|:--|:--|
| `wigle_vault.py` | The whole tool. |
| `requirements.txt` | `requests>=2.25.0`. |
| `RUN.bat` | Windows launcher for people who have Python. |
| `wigle-vault-mac.sh` | The macOS runner (also attached to the release). |
| `WiGLE-Vault.spec`, `BUILD_INSTRUCTIONS.md` | How the Windows program is built. |
| `tools/readme/` | Everything that makes the pictures on this page, including the local stand-in for the WiGLE API. |
| `docs/media/` | The pictures. |

**How it is built and delivered.** The script needs no build. For a release, the Windows program is built with PyInstaller as `BUILD_INSTRUCTIONS.md` describes, zipped with its launcher and help files, and attached to a GitHub release together with the macOS runner.

**Licences of what is used**

| Part | Licence |
|:--|:--|
| WiGLE Vault | MIT ([LICENSE](./LICENSE)) |
| requests | Apache 2.0 |
| three.js (README hero only) | MIT (`tools/readme/vendor/LICENSE.txt`) |
| Cinzel Decorative, Big Shoulders Display, DM Sans, DM Mono (in the pictures only) | SIL Open Font License 1.1 |

<br>

## `> questions`

**Is it safe to give it my token?**
The script is 225 lines and you can read every one. It sends the token to `api.wigle.net` over HTTPS and to no other address, makes only `GET` requests, and writes nothing but the CSVs.

**Can it change or delete anything on my WiGLE account?**
No. It only reads your upload list and downloads the files.

**Can I stop it and carry on later?**
Yes: run it again and it skips what is already in the vault. If it was stopped in the middle of a file, delete that last file first (see [Good to know](#-usage)).

**What can I do with the CSVs?**
Open them in a spreadsheet, load them into QGIS or another mapping program, or read them with Python or R. The projects under [related_projects](#-related_projects) merge them, convert them and search them.

<br>

## `> problems`

| You see | What it means | What to do |
|:--|:--|:--|
| `Authentication failed! Check your token.` | WiGLE answered 401: the token is wrong. | Copy the **Encoded for use** value again, whole, from <https://wigle.net/account>. |
| `Error fetching transactions: ...` | The upload list could not be read (no connection, WiGLE not answering). | Check your connection and run it again. |
| `Failed: ...` on a download line | That one file did not arrive. The run goes on. | Delete that file from the vault if it is there, then run again. |
| Windows or an antivirus stops `WiGLE-Vault.exe` | The program is not code-signed, and PyInstaller programs are often flagged. | Allow it, or use the Python script instead. |
| `Python 3 is not installed` on macOS | The runner needs Python 3. | Install it from <https://www.python.org/downloads/> and run the runner again. |

<br>

## `> related_projects`

| Project | What it does with your vault |
|:--|:--|
| [csv-merger](https://github.com/Ringmast4r/csv-merger) | Merges many CSV files into one. |
| [wardriving-converter](https://github.com/Ringmast4r/wardriving-converter) | Converts wardriving files between formats (WiGLE, Kismet, KML and more). |
| [FLOCK-CSV-EXAMINER](https://github.com/Ringmast4r/FLOCK-CSV-EXAMINER) | Looks through wardriving CSVs for Flock Safety cameras and maps them. |

<br>

## `> license`

MIT. See [LICENSE](./LICENSE). Made by [Ringmast4r](https://github.com/Ringmast4r) for the wardriving community.

WiGLE Vault is an independent tool. It is not made or endorsed by WiGLE; it uses the WiGLE API with your own account and token.

<p align="center"><img src="docs/media/foot.webp" width="100%" alt="WiGLE Vault · Ringmast4r · your wardriving history, on your own disk"></p>
