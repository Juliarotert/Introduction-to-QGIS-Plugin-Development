# Introduction to QGIS Plugin Development
Collection of Material for a Workshop about QGIS Plugin Development.

## Objective
* learn some PyQGIS
* first steps of developing a QGIS Plugin
* understand the process of QGIS plugin development

## First Steps
1. [Install](https://www.qgis.org/download/) QGIS in a minimum version of 4.0 (latest release)
2. Install QT6 designer:
```
sudo apt update
sudo apt install designer-qt6
/usr/lib/qt6/bin/designer
```

## Hands-On
### PyQGIS

Open the Python Console: *Plugins > Python Console* (or `Ctrl+Alt+P`).
Copy the snippets below **one after another** into the console and watch what happens in QGIS.
Change values (names, coordinates, zoom factor, ...) and run them again – just play around!

> The console already imports `qgis.core`, `qgis.gui`, the Qt classes and `os`.
> `iface` is the QGIS interface: your entry point to the map canvas, layers, toolbars, ...

#### 1. Add a WMS layer (aerial image of NRW)
A raster layer is created from a WMS URL and added to the project.
```python
wms_url = (
    "url=https://www.wms.nrw.de/geobasis/wms_nw_dop"
    "&layers=nw_dop_rgb"
    "&styles="
    "&format=image/jpeg"
    "&crs=EPSG:25832"
)
wms_layer = QgsRasterLayer(wms_url, "NRW Luftbild (WMS)", "wms")
QgsProject.instance().addMapLayer(wms_layer)
```

#### 2. Zoom the map
`zoomByFactor` < 1 zooms in, > 1 zooms out. Try `2` as well.
```python
iface.mapCanvas().zoomByFactor(0.5)
```

#### 3. Change the project CRS
Sets the coordinate reference system of the project to ETRS89 / UTM zone 32N.
```python
project = QgsProject.instance()
project.setCrs(QgsCoordinateReferenceSystem("EPSG:25832"))
```

#### 4. Add a vector layer from a file
Loads the land-use shapefile from this repository. Adjust `plugin_dir` if your folder has a different name (e.g. `...-main`).
```python
plugin_dir = os.path.join(QgsApplication.qgisSettingsDirPath(), "python", "plugins", "Introduction-to-QGIS-Plugin-Development")
path = os.path.join(plugin_dir, "Workshop Daten", "liegenschaftskataster-nutzart", "liegenschaftskataster-nutzart.shp")
layer = QgsVectorLayer(path, "Nutzart", "ogr")
print(layer.isValid(), layer.featureCount())
QgsProject.instance().addMapLayer(layer)
```

#### 5. Create a temporary (memory) layer
A new, empty point layer with one text attribute `Name` – it only exists in memory.
```python
layer = QgsVectorLayer("Point?crs=EPSG:25832", "My_Temporary_Layer", "memory")
provider = layer.dataProvider()
provider.addAttributes([QgsField("Name", QMetaType.Type.QString)])
layer.updateFields()
QgsProject.instance().addMapLayer(layer)
```

#### 6. Add a feature to the memory layer
A feature = geometry + attributes. Run it a few times with other coordinates and names.
```python
feat = QgsFeature(layer.fields())
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(405000, 5757000)))
feat.setAttribute("Name", "Münster")
provider.addFeature(feat)
layer.updateExtents()
iface.mapCanvas().refresh()
iface.showAttributeTable(layer)
```

#### 7. Get a layer
Two ways to get a layer object: the active (selected) layer, or by its name.
```python
layer = iface.activeLayer()
layer = QgsProject.instance().mapLayersByName("Nutzart")[0]
print(layer.name(), layer.crs().authid(), layer.featureCount())
```

#### 8. Look at features and attributes
Loops over the first features of the active layer and prints attributes and area.
```python
layer = iface.activeLayer()
for i, feat in enumerate(layer.getFeatures()):
    print(feat["nutzart"], feat.geometry().area())
    if i == 9:
        break
```

#### 9. Useful helpers
Zoom to the active layer, open its attribute table, refresh the map.
```python
iface.zoomToActiveLayer()
iface.showAttributeTable(iface.activeLayer())
iface.mapCanvas().refresh()
```

#### 10. Delete all features of a layer
⚠️ Edits the data source! Only use it on your memory layer (select it first).
```python
layer = iface.activeLayer()
with edit(layer):
    layer.deleteFeatures(layer.allFeatureIds())
iface.mapCanvas().refresh()
```

#### 11. Run a complete script: Green space analysis
Now a whole script instead of single lines: *Python Console > Show Editor* (notepad icon) > *Open Script...* > [`Workshop Skripte/Green_Space_Analysis.py`](Workshop%20Skripte/Green_Space_Analysis.py) > *Run Script* (▶).

The script asks which land-use types count as green space and how far people may walk. It then creates a new green-space layer, calculates a walking-distance zone, finds the residential areas outside of it, and styles and labels all results. Afterwards, read the code: dialogs, processing algorithms, renderers and labels are all in there.

### Plugin-Development

This repository **is** a QGIS plugin. Clone it directly into your QGIS plugin folder:

```bash
cd ~/.local/share/QGIS/QGIS4/profiles/default/python/plugins/
git clone <repository-url>
```

(Windows: `%APPDATA%\QGIS\QGIS4\profiles\default\python\plugins\`)

Then restart QGIS, open *Plugins > Manage and Install Plugins... > Installed* and activate **My First Plugin (CHANGE ME)**.
Also install the plugin **Plugin Reloader**: after every change, reload your plugin with it instead of restarting QGIS.

#### Plugin structure

| File | Purpose |
|------|---------|
| `metadata.txt` | Name, version, author, ... shown in the Plugin Manager |
| `__init__.py` | Entry point – QGIS calls `classFactory()` |
| `plugin.py` | Adds toolbar button + menu entry, opens the dialog |
| `workshop_dialog.ui` | Layout of the dialog – edit it in **Qt Designer** |
| `workshop_dialog.py` | Logic of the dialog – **the tasks are here** |
| `icon.svg` | Toolbar icon |

#### How a button works

1. **Qt Designer:** place a `QPushButton` in the dialog and set its `objectName` in the *Property Editor*.
2. **Python:** connect the button's `clicked` signal to a method, e.g. `self.btnZoomIn.clicked.connect(self.zoom_in)`.
3. **Python:** write the method that does the work.

Look at the working example **Zoom in** (`btnZoomIn`) in `workshop_dialog.py`.

#### Tasks

For each task the PyQGIS method in `workshop_dialog.py` is already written – only the button and the `connect` line are missing.
Workflow for every task: edit `.ui` in Qt Designer → save → uncomment the `connect` line → *Plugin Reloader* → test → `git commit`.

Open the dialog in Qt Designer:
```bash
/usr/lib/qt6/bin/designer workshop_dialog.ui
```
Put your new widgets into the group box **Your buttons**.

- **Task 0 – Make it yours:** Replace all `CHANGE ME` values in `metadata.txt`. Reload the plugin and check the Plugin Manager.
- **Task 1 – Aerial image:** Add a button with objectName `btnAddWms` (text e.g. *Add aerial image*) and make the commented code for TASK 1 usable.
- **Task 2 – Workshop data:** Add a button `btnAddShapefile` that loads the shapefile from `Workshop Daten/`.
- **Task 3 – Own layer:** Add a button `btnCreatePointLayer` that creates a temporary point layer.
- **Task 4 – Layer selection:** Add a `QgsMapLayerComboBox` (`mapLayerComboBox`) and a button `btnZoomToLayer`. Select a layer in the dropdown, click the button → the map zooms to that layer.
  The widget is in the Designer's widget box under **QGIS custom widgets** (on Windows use *Qt Designer with QGIS custom widgets* from the start menu).
- **Task 5 – New attribute:** Add a `QLineEdit` (`lineEditFieldName`) and a button `btnAddField`. Typing a name and clicking the button adds a new text attribute to the layer selected in the dropdown from Task 4.
  Try it with your memory layer from Task 3. (Shapefiles allow max. 10 characters per field name.)

> **Hint:** If the plugin does not load after a change, check *View > Panels > Log Messages* (tab *Python error*). A typo in the `objectName` is the most common error: `AttributeError: 'WorkshopDialog' object has no attribute 'btn...'`.

#### Bonus tasks

- Change the window title and the intro text in Qt Designer.
- Write your own method: e.g. a button that deletes all features of the active layer (see `Workshop Skripte/First_Interaction.py`).
- Show only vector layers in the dropdown (Designer property `filters`, or in Python `self.mapLayerComboBox.setFilters(Qgis.LayerFilter.VectorLayer)`).
- Add a `QComboBox` next to the field name in Task 5 so the user can choose the field type (text, integer, decimal).
- Replace `icon.svg` with your own icon.
