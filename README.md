# Introduction to QGIS Plugin Development
Collection of Material for a Workshop about QGIS Plugin Development.

## Objective
* learn some PyQGIS
* first steps of developing a QGIS Plugin
* understand the process of QGIS plugin development

## Setup (please do this before the workshop)

You need **QGIS ≥ 4.0** (Qt6) and **Qt Designer** (Qt6, ideally with the QGIS custom widgets)

QGIS download: https://www.qgis.org/download/

### Windows
1. Download QGIS (latest release)
2. Qt Designer is included

### Ubuntu / Debian
Install QGIS, Qt Designer and the QGIS Designer widgets:
```bash
sudo apt update
sudo apt install qgis python3-qgis designer-qt6 libqgis-customwidgets
```
Start the Designer with `/usr/lib/qt6/bin/designer`.

### Fedora
```bash
sudo dnf install qgis python3-qgis qt6-designer
```

### Check before the workshop
1. Start QGIS once (this creates the profile folder). *Help > About* shows version 4.x.
2. *Plugins > Python Console* opens and `print(Qgis.version())` works.
3. Open Qt Designer: in the *Widget Box* on the left there is a section **QGIS custom widgets** (only needed for Task 4 – if it is missing, the rest still works).
