# Version für QGIS 4 (Qt6) - funktioniert auch in QGIS 3.38 und neuer.
# Für ältere QGIS-3-Versionen: First_Interaction_QGIS3.py

# WMS hinzufügen
wms_url = (
    "url=https://www.wms.nrw.de/geobasis/wms_nw_dop"
    "&layers=nw_dop_rgb"
    "&styles="
    "&format=image/jpeg"
    "&crs=EPSG:25832"
)
wms_layer = QgsRasterLayer(wms_url, "NRW Luftbild (WMS)", "wms")
QgsProject.instance().addMapLayer(wms_layer)


# Zoomen
iface.mapCanvas().zoomByFactor(0.5)


# Projekt-KBS ändern
projekt = QgsProject.instance()
projekt.setCrs(QgsCoordinateReferenceSystem("EPSG:25832"))


# Vektorlayer hinzufügen
# Pfad relativ zum QGIS-Profilordner (ggf. Ordnernamen des Plugins anpassen)
plugin_dir = os.path.join(QgsApplication.qgisSettingsDirPath(), "python", "plugins", "Introduction-to-QGIS-Plugin-Development")
pfad = os.path.join(plugin_dir, "Data", "liegenschaftskataster-nutzart", "liegenschaftskataster-nutzart.shp")
layer = QgsVectorLayer(pfad, "Nutzart", "ogr")
QgsProject.instance().addMapLayer(layer)


# Vektorlayer erstellen
layer = QgsVectorLayer("Point?crs=EPSG:25832", "Mein_Temporaerlayer", "memory")
provider = layer.dataProvider()
provider.addAttributes([QgsField("Name", QMetaType.Type.QString)])
layer.updateFields()

QgsProject.instance().addMapLayer(layer)
iface.showAttributeTable(iface.activeLayer())

feat = QgsFeature(layer.fields())
feat.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(405000, 5757000)))
feat.setAttribute("Name", "Münster")

provider.addFeature(feat)
iface.showAttributeTable(iface.activeLayer())
iface.mapCanvas().refresh()


# allgemein praktische Funktionen
layer = iface.activeLayer()
layer = QgsProject.instance().mapLayersByName("layer name you like")[0]
layer.setCrs(QgsCoordinateReferenceSystem('EPSG:4326'))
with edit(layer):
  layer.deleteFeatures(layer.allFeatureIds())

iface.mapCanvas().refresh()
iface.showAttributeTable(iface.activeLayer())
iface.zoomToActiveLayer()


