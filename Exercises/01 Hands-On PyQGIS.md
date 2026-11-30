# 01 Hands-On PyQGIS
## PyQGIS and QGIS Python Console
Open the Python Console: *Plugins > Python Console* (or `Ctrl+Alt+P`).
Copy the snippets below **one after another** into the console and watch what happens in QGIS.
Change values (names, coordinates, zoom factor, ...) and run them again – just play around!

> The console already imports `qgis.core`, `qgis.gui`, the Qt classes and `os`.
> `iface` is the QGIS interface: your entry point to the map canvas, layers, toolbars, ...
>
> **QGIS 3 or QGIS 4?** Almost everything is identical. The only difference in the snippets is the field type in step 5 – both variants are given there.
> All snippets are also collected in a script: [`Scripts/First_Interaction_QGIS4.py`](../Scripts/First_Interaction_QGIS4.py) / [`Scripts/First_Interaction_QGIS3.py`](../Scripts/First_Interaction_QGIS3.py).

## Task 1: Interact with QGIS via Python Console
### 1. Add a WMS layer (aerial image of NRW)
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

### 2. Zoom the map
`zoomByFactor` < 1 zooms in, > 1 zooms out. Try `2` as well.
```python
iface.mapCanvas().zoomByFactor(0.5)
```

### 3. Change the project CRS
Sets the coordinate reference system of the project to ETRS89 / UTM zone 32N.
```python
project = QgsProject.instance()
project.setCrs(QgsCoordinateReferenceSystem("EPSG:25832"))
```

### 4. Add a vector layer from a file
Loads the land-use shapefile from this repository. Adjust `plugin_dir` if your folder has a different name (e.g. `...-main`).
```python
plugin_dir = os.path.join(QgsApplication.qgisSettingsDirPath(), "python", "plugins", "Introduction-to-QGIS-Plugin-Development")
path = os.path.join(plugin_dir, "Data", "liegenschaftskataster-nutzart", "liegenschaftskataster-nutzart.shp")
layer = QgsVectorLayer(path, "Nutzart", "ogr")
print(layer.isValid(), layer.featureCount())
QgsProject.instance().addMapLayer(layer)
```

### 5. Create a temporary (memory) layer
A new, empty point layer with one text attribute `Name` – it only exists in memory.

**QGIS 4** (also works in QGIS ≥ 3.38):
```python
layer = QgsVectorLayer("Point?crs=EPSG:25832", "My_Temporary_Layer", "memory")
provider = layer.dataProvider()
provider.addAttributes([QgsField("Name", QMetaType.Type.QString)])
layer.updateFields()
QgsProject.instance().addMapLayer(layer)
```

**QGIS 3:**
```python
layer = QgsVectorLayer("Point?crs=EPSG:25832", "My_Temporary_Layer", "memory")
provider = layer.dataProvider()
provider.addAttributes([QgsField("Name", QVariant.String)])
layer.updateFields()
QgsProject.instance().addMapLayer(layer)
```
> Why? Qt6 removed `QVariant.Type`, so QGIS 4 uses `QMetaType.Type` for field types.

### 6. Add a feature to the memory layer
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

### 7. Get a layer
Two ways to get a layer object: the active (selected) layer, or by its name.
```python
layer = iface.activeLayer()
layer = QgsProject.instance().mapLayersByName("Nutzart")[0]
print(layer.name(), layer.crs().authid(), layer.featureCount())
```

### 8. Look at features and attributes
Loops over the first features of the active layer and prints attributes and area.
```python
layer = iface.activeLayer()
for i, feat in enumerate(layer.getFeatures()):
    print(feat["nutzart"], feat.geometry().area())
    if i == 9:
        break
```

### 9. Useful helpers
Zoom to the active layer, open its attribute table, refresh the map.
```python
iface.zoomToActiveLayer()
iface.showAttributeTable(iface.activeLayer())
iface.mapCanvas().refresh()
```

### 10. Delete all features of a layer
⚠️ Edits the data source! Only use it on your memory layer (select it first).
```python
layer = iface.activeLayer()
with edit(layer):
    layer.deleteFeatures(layer.allFeatureIds())
iface.mapCanvas().refresh()
```

## Task 2: Run a complete script: Green space analysis
Now a whole script instead of single lines: *Python Console > Show Editor* (notepad icon) > *Open Script...* > [`Scripts/Green_Space_Analysis.py`](../Scripts/Green_Space_Analysis.py) > *Run Script* (▶).

This script works in QGIS 3 and QGIS 4. The script asks which land-use types count as green space and how far people may walk. It then creates a new green-space layer, calculates a walking-distance zone, finds the residential areas outside of it, and styles and labels all results. Afterwards, read the code: dialogs, processing algorithms, renderers and labels are all in there.