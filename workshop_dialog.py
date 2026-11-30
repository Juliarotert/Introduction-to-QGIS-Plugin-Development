"""
The workshop dialog.

The layout of the dialog lives in workshop_dialog.ui - open it in Qt Designer:
    designer workshop_dialog.ui

Every widget you place in Qt Designer has an "objectName" (see the Property
Editor). After loading the .ui file, each widget is available in this class
as  self.<objectName>  - e.g. the button "btnZoomIn" is  self.btnZoomIn.

How a button works:
    1. Place a QPushButton in Qt Designer and give it an objectName.
    2. Connect its "clicked" signal to a method in __init__ below.
    3. Write the method that does the actual work.

The functions for TASK 1-5 are already written. You only have to do
steps 1 and 2 - see the README for details.
"""

import os

from qgis.core import (
    Qgis,
    QgsCoordinateReferenceSystem,
    QgsFeature,
    QgsField,
    QgsGeometry,
    QgsPointXY,
    QgsProject,
    QgsRasterLayer,
    QgsVectorLayer,
)
from qgis.PyQt import uic
from qgis.PyQt.QtWidgets import QDialog

PLUGIN_DIR = os.path.dirname(__file__)

# Field type "text" for QgsField - works in QGIS 3 and QGIS 4:
#   QGIS >= 3.38 (and QGIS 4): QMetaType.Type.QString
#   QGIS <  3.38:              QVariant.String  (QVariant.Type no longer exists in Qt6)
if Qgis.QGIS_VERSION_INT >= 33800:
    from qgis.PyQt.QtCore import QMetaType

    TEXT_FIELD_TYPE = QMetaType.Type.QString
else:
    from qgis.PyQt.QtCore import QVariant

    TEXT_FIELD_TYPE = QVariant.String

# Load the .ui file created with Qt Designer
FORM_CLASS, _ = uic.loadUiType(os.path.join(PLUGIN_DIR, "workshop_dialog.ui"))


class WorkshopDialog(QDialog, FORM_CLASS):
    def __init__(self, iface, parent=None):
        super().__init__(parent)
        self.setupUi(self)  # builds all widgets from the .ui file
        self.iface = iface

        # ------------------------------------------------------------------
        # Connect buttons (signals) to methods (slots)
        # ------------------------------------------------------------------

        # EXAMPLE - already working: the button "btnZoomIn" from the .ui file
        self.btnZoomIn.clicked.connect(self.zoom_in)

        # TASK 1: add a QPushButton with objectName "btnAddWms", then uncomment:
        # self.btnAddWms.clicked.connect(self.add_wms_layer)

        # TASK 2: add a QPushButton with objectName "btnAddShapefile", then uncomment:
        # self.btnAddShapefile.clicked.connect(self.add_shapefile)

        # TASK 3: add a QPushButton with objectName "btnCreatePointLayer", then uncomment:
        # self.btnCreatePointLayer.clicked.connect(self.create_point_layer)

        # TASK 4: add a QgsMapLayerComboBox with objectName "mapLayerComboBox" AND
        #         a QPushButton with objectName "btnZoomToLayer", then uncomment:
        # self.btnZoomToLayer.clicked.connect(self.zoom_to_layer)

        # TASK 5: add a QLineEdit with objectName "lineEditFieldName" AND
        #         a QPushButton with objectName "btnAddField", then uncomment:
        #         (uses the layer dropdown from TASK 4!)
        # self.btnAddField.clicked.connect(self.add_text_field)

    # ----------------------------------------------------------------------
    # Small helper: show a message in the blue bar above the map
    # ----------------------------------------------------------------------
    def show_message(self, text):
        self.iface.messageBar().pushInfo("My First Plugin", text)

    # ======================================================================
    # EXAMPLE - zoom into the map
    # ======================================================================
    def zoom_in(self):
        self.iface.mapCanvas().zoomByFactor(0.5)
        self.show_message("Zoomed in.")

    # ======================================================================
    # TASK 1 - add the NRW aerial image as WMS layer
    # ======================================================================
    def add_wms_layer(self):
        wms_url = (
            "url=https://www.wms.nrw.de/geobasis/wms_nw_dop"
            "&layers=nw_dop_rgb"
            "&styles="
            "&format=image/jpeg"
            "&crs=EPSG:25832"
        )
        wms_layer = QgsRasterLayer(wms_url, "NRW Luftbild (WMS)", "wms")
        if not wms_layer.isValid():
            self.iface.messageBar().pushWarning("My First Plugin", "WMS could not be loaded.")
            return

        project = QgsProject.instance()
        project.setCrs(QgsCoordinateReferenceSystem("EPSG:25832"))
        project.addMapLayer(wms_layer)
        self.show_message("WMS layer added.")

    # ======================================================================
    # TASK 2 - add the shapefile shipped in the folder "Data"
    # ======================================================================
    def add_shapefile(self):
        path = os.path.join(
            PLUGIN_DIR,
            "Data",
            "liegenschaftskataster-nutzart",
            "liegenschaftskataster-nutzart.shp",
        )
        layer = QgsVectorLayer(path, "Nutzart", "ogr")
        if not layer.isValid():
            self.iface.messageBar().pushWarning("My First Plugin", f"Could not load {path}")
            return

        QgsProject.instance().addMapLayer(layer)
        self.iface.setActiveLayer(layer)
        self.iface.zoomToActiveLayer()
        self.show_message(f"Layer '{layer.name()}' with {layer.featureCount()} features added.")

    # ======================================================================
    # TASK 3 - create a temporary point layer with one feature
    # ======================================================================
    def create_point_layer(self):
        layer = QgsVectorLayer("Point?crs=EPSG:25832", "My_Temporary_Layer", "memory")
        provider = layer.dataProvider()
        provider.addAttributes([QgsField("Name", TEXT_FIELD_TYPE)])
        layer.updateFields()

        feature = QgsFeature(layer.fields())
        feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(405000, 5757000)))
        feature.setAttribute("Name", "Münster")
        provider.addFeature(feature)
        layer.updateExtents()

        QgsProject.instance().addMapLayer(layer)
        self.iface.showAttributeTable(layer)
        self.show_message("Point layer created.")

    # ======================================================================
    # TASK 4 - zoom to the layer selected in the layer dropdown
    # ======================================================================
    def zoom_to_layer(self):
        layer = self.mapLayerComboBox.currentLayer()
        if layer is None:
            self.iface.messageBar().pushWarning("My First Plugin", "Please select a layer.")
            return

        self.iface.setActiveLayer(layer)
        self.iface.zoomToActiveLayer()
        self.show_message(f"Zoomed to '{layer.name()}'.")

    # ======================================================================
    # TASK 5 - add a new text attribute to the layer selected in the dropdown
    # ======================================================================
    def add_text_field(self):
        layer = self.mapLayerComboBox.currentLayer()
        field_name = self.lineEditFieldName.text().strip()

        # First check the input, then change the data
        if not isinstance(layer, QgsVectorLayer):
            self.iface.messageBar().pushWarning("My First Plugin", "Please select a vector layer.")
            return
        if not field_name:
            self.iface.messageBar().pushWarning("My First Plugin", "Please enter a field name.")
            return
        if layer.fields().indexOf(field_name) != -1:
            self.iface.messageBar().pushWarning("My First Plugin", f"Field '{field_name}' already exists.")
            return

        # Add the field to the data source, then refresh the layer's field list
        success = layer.dataProvider().addAttributes([QgsField(field_name, TEXT_FIELD_TYPE)])
        layer.updateFields()
        if not success:
            self.iface.messageBar().pushWarning("My First Plugin", f"Could not add field '{field_name}'.")
            return

        self.iface.showAttributeTable(layer)
        self.show_message(f"Text field '{field_name}' added to '{layer.name()}'.")
