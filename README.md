# Introduction to QGIS Plugin Development
Collection of Material for a Workshop about QGIS Plugin Development.

## Objective
* learn some PyQGIS
* first steps of developing a QGIS Plugin
* understand the process of QGIS plugin development

## Setup (please do this before the workshop)

You need **QGIS 4.x** (Qt6) **or QGIS 3.x** (Qt5, ≥ 3.22, ideally the current LTR) and the matching **Qt Designer** (ideally with the QGIS custom widgets).
The workshop material works with both versions – where something differs, both variants are given (marked **QGIS 3** / **QGIS 4**).

QGIS download: https://www.qgis.org/download/

| | QGIS 4 | QGIS 3 |
|---|---|---|
| Qt / PyQt | Qt6 / PyQt6 | Qt5 / PyQt5 |
| Qt Designer | Qt6 Designer | Qt5 Designer |
| Plugin folder (Linux) | `~/.local/share/QGIS/QGIS4/profiles/default/python/plugins/` | `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/` |
| Plugin folder (Windows) | `%APPDATA%\QGIS\QGIS4\profiles\default\python\plugins\` | `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\` |

### Windows
1. Download QGIS (QGIS 4 or the QGIS 3 LTR)
2. Qt Designer is included (start menu: *Qt Designer with QGIS custom widgets*)

### Ubuntu / Debian
Install QGIS, Qt Designer and the QGIS Designer widgets.

**QGIS 4:**
```bash
sudo apt update
sudo apt install qgis python3-qgis designer-qt6 libqgis-customwidgets
```
Start the Designer with `/usr/lib/qt6/bin/designer`.

**QGIS 3:**
```bash
sudo apt update
sudo apt install qgis python3-qgis qttools5-dev-tools libqgis-customwidgets
```
Start the Designer with `designer` (or `/usr/lib/qt5/bin/designer`).

### Fedora
**QGIS 4:**
```bash
sudo dnf install qgis python3-qgis qt6-designer
```
**QGIS 3:**
```bash
sudo dnf install qgis python3-qgis qt5-designer
```

### Check before the workshop
1. Start QGIS once (this creates the profile folder). *Help > About* shows version 4.x or 3.x.
2. *Plugins > Python Console* opens and `print(Qgis.version())` works.
3. Open Qt Designer: in the *Widget Box* on the left there is a section **QGIS custom widgets** (only needed for Task 4 – if it is missing, the rest still works).
