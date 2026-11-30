# Introduction to QGIS Plugin Development
Collection of Material for a Workshop about QGIS Plugin Development.

## Objective
* learn some PyQGIS
* first steps of developing a QGIS Plugin
* understand the process of QGIS plugin development

## Setup (please do this before the workshop)

You need **QGIS 4.x** (Qt6) **or QGIS 3.x** (Qt5, ≥ 3.22, ideally the current LTR) and the matching **Qt Designer** (ideally with the QGIS custom widgets).
The workshop material works with both versions – where something differs, both variants are given (marked **QGIS 3** / **QGIS 4**).

QGIS download page: https://www.qgis.org/download/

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
1. Start QGIS once (this creates the profile folder). 
2. Open Qt Designer: in the *Widget Box* on the left there is a section **QGIS custom widgets** (only needed for Task 4 – if it is missing, the rest still works).


## Exercises
1. [PyQGIS](https://github.com/Juliarotert/Introduction-to-QGIS-Plugin-Development/blob/main/Exercises/01%20Hands-On%20PyQGIS.md)
2. [QGIS Plugin Development](https://github.com/Juliarotert/Introduction-to-QGIS-Plugin-Development/blob/main/Exercises/02%20Hands-On%20Plugin%20Development.md)