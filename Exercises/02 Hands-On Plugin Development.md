# 02 Hands-On QGIS Plugin Development
## Plugin-Development

This repository **is** a QGIS plugin – the same code runs in QGIS 3 and QGIS 4. Clone it directly into the plugin folder of your active QGIS profile or download this repo and install the Plugin via .zip.

Then restart QGIS, open *Plugins > Manage and Install Plugins... > Installed* and activate **My First Plugin (CHANGE ME)**.
Also install the plugin **Plugin Reloader**: after every change, reload your plugin with it instead of restarting QGIS.

### Plugin structure

| File | Purpose |
|------|---------|
| `metadata.txt` | Name, version, author, ... shown in the Plugin Manager |
| `__init__.py` | Entry point – QGIS calls `classFactory()` |
| `plugin.py` | Adds toolbar button + menu entry, opens the dialog |
| `workshop_dialog.ui` | Layout of the dialog – edit it in **Qt Designer** |
| `workshop_dialog.py` | Logic of the dialog – **the tasks are here** |
| `icon.svg` | Toolbar icon |

### How a button works

1. **Qt Designer:** place a `QPushButton` in the dialog and set its `objectName` in the *Property Editor*.
2. **Python:** connect the button's `clicked` signal to a method, e.g. `self.btnZoomIn.clicked.connect(self.zoom_in)`.
3. **Python:** write the method that does the work.

Look at the working example **Zoom in** (`btnZoomIn`) in `workshop_dialog.py`.

### Tasks

For each task the PyQGIS method in `workshop_dialog.py` is already written – only the button and the `connect` line are missing.
Workflow for every task: edit `.ui` in Qt Designer → save → uncomment the `connect` line → *Plugin Reloader* → test → `git commit`.

Open the workshop_dialog.ui file in Qt Designer.

> Use the Designer that matches your QGIS version. A `.ui` file saved with the Qt6 Designer may contain enum names (e.g. `Qt::Orientation::Vertical`) that older QGIS 3 versions cannot read.

Put your new widgets into the group box **Your buttons**.

- **(Task 0 – Make it yours:** Replace all `CHANGE ME` values in `metadata.txt`.)
- **Task 1 – Aerial image:** Add a button with objectName `btnAddWms` (text e.g. *Add aerial image*) and make the commented code for TASK 1 usable.
- **Task 2 – Workshop data:** Add a button `btnAddShapefile` that loads the shapefile from `Data/`.
- **Task 3 – Own layer:** Add a button `btnCreatePointLayer` that creates a temporary point layer.
- **Task 4 – Layer selection:** Add a `QgsMapLayerComboBox` (`mMapLayerComboBox`) and a button `btnZoomToLayer`. Select a layer in the dropdown, click the button → the map zooms to that layer.
  The widget is in the Designer's widget box under **QGIS custom widgets** (on Windows use *Qt Designer with QGIS custom widgets* from the start menu).
- **Task 5 – New attribute:** Add a `QLineEdit` (`lineEditFieldName`) and a button `btnAddField`. Typing a name and clicking the button adds a new text attribute to the layer selected in the dropdown from Task 4.
  Try it with your memory layer from Task 3. (Shapefiles allow max. 10 characters per field name.)
- **(Task 6 – UI Improvements:** Add some headings or further elements of your choice.)

> **How does one plugin run in both versions?** QGIS provides the module `qgis.PyQt`, which loads PyQt5 in QGIS 3 and PyQt6 in QGIS 4 – so always import Qt classes from `qgis.PyQt...`, never from `PyQt5`/`PyQt6` directly. The few real differences are handled in the code:
> `QAction` (moved from `QtWidgets` to `QtGui`, see `plugin.py`) and the field type `QVariant.String` vs. `QMetaType.Type.QString` (see `workshop_dialog.py`).
