"""
GREEN SPACE ACCESSIBILITY - How far is it from home to the next green space?
============================================================================

The script uses the land-use data (Liegenschaftskataster, Dortmund) from the
folder "Data" and answers the question:

    "Which residential areas are NOT within walking distance of a green space?"

What happens:
    1. You choose which land-use types count as "green" and the walking distance
    2. A new layer with all green spaces is created (extract + reproject)
    3. A walking-distance zone (buffer) is calculated around the green spaces
    4. Residential areas outside this zone are cut out (difference)
    5. All result layers are styled and labelled, a summary is shown

Works in QGIS 3 (>= 3.22) and QGIS 4 - no separate version needed.

How to run it:
    Plugins > Python Console > "Show Editor" (notepad icon) >
    open this file (or paste it) > "Run Script" (green triangle)
"""

import glob
import os

import processing
from qgis.core import (
    QgsApplication,
    QgsCategorizedSymbolRenderer,
    QgsClassificationJenks,
    QgsCoordinateReferenceSystem,
    QgsFillSymbol,
    QgsGradientColorRamp,
    QgsGraduatedSymbolRenderer,
    QgsPalLayerSettings,
    QgsProject,
    QgsRasterLayer,
    QgsRendererCategory,
    QgsSingleSymbolRenderer,
    QgsTextBufferSettings,
    QgsTextFormat,
    QgsVectorLayer,
    QgsVectorLayerSimpleLabeling,
)
from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtGui import QColor, QFont
from qgis.PyQt.QtWidgets import (
    QApplication,
    QCheckBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QLabel,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QProgressDialog,
    QSpinBox,
    QVBoxLayout,
)
from qgis.utils import iface

TITLE = "Green Space Accessibility"
TARGET_CRS = "EPSG:25832"  # metric CRS -> distances and areas in metres
LAND_USE_FIELD = "nutzart"
RESIDENTIAL_TYPES = ["Wohnbauflaeche", "Flaeche Gemischter Nutzung"]
DEFAULT_GREEN_TYPES = ["Wald", "Gehoelz", "Sport Freizeit Und Erholungsflaeche", "Friedhof"]

# One shade of green per land-use type (unknown types get a fallback green)
GREEN_COLORS = {
    "Wald": "#2d6a2e",
    "Gehoelz": "#4f8f3a",
    "Sport Freizeit Und Erholungsflaeche": "#7fbf4d",
    "Friedhof": "#9cb88a",
    "Landwirtschaft": "#c9dc8f",
    "Sumpf": "#6e9c7f",
}


# =============================================================================
# 1. Find the land-use data
# =============================================================================
def find_land_use_layer():
    """Use an already loaded layer, the workshop data, or ask the user."""
    # a) Layer already in the project (e.g. loaded with the plugin, TASK 2)?
    for layer in QgsProject.instance().mapLayers().values():
        if isinstance(layer, QgsVectorLayer) and LAND_USE_FIELD in layer.fields().names():
            return layer

    # b) Workshop data inside the plugin folder?
    plugins_dir = os.path.join(QgsApplication.qgisSettingsDirPath(), "python", "plugins")
    pattern = os.path.join(plugins_dir, "*", "Data", "liegenschaftskataster-nutzart", "*.shp")
    candidates = glob.glob(pattern)

    # c) Otherwise: let the user pick the file
    if candidates:
        path = candidates[0]
    else:
        path, _ = QFileDialog.getOpenFileName(
            iface.mainWindow(), "Select the land-use shapefile", "", "Shapefile (*.shp)"
        )
        if not path:
            return None

    layer = QgsVectorLayer(path, "Nutzart", "ogr")
    return layer if layer.isValid() else None


# =============================================================================
# 2. Settings dialog - built in pure Python, no .ui file needed
# =============================================================================
class SettingsDialog(QDialog):
    def __init__(self, land_use_types, parent=None):
        super().__init__(parent)
        self.setWindowTitle(TITLE)
        layout = QVBoxLayout(self)

        layout.addWidget(QLabel("<b>Which land-use types count as green space?</b>"))
        self.list_widget = QListWidget()
        for land_use in land_use_types:
            item = QListWidgetItem(land_use)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            checked = land_use in DEFAULT_GREEN_TYPES
            item.setCheckState(Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked)
            self.list_widget.addItem(item)
        layout.addWidget(self.list_widget)

        form = QFormLayout()
        self.distance = QSpinBox()
        self.distance.setRange(50, 3000)
        self.distance.setSingleStep(50)
        self.distance.setValue(300)
        self.distance.setSuffix(" m")
        form.addRow("Maximum walking distance:", self.distance)

        self.min_size = QSpinBox()
        self.min_size.setRange(0, 50)
        self.min_size.setValue(1)
        self.min_size.setSuffix(" ha")
        form.addRow("Ignore green spaces smaller than:", self.min_size)

        self.aerial = QCheckBox("Add aerial image (WMS NRW) as background")
        self.aerial.setChecked(True)
        form.addRow(self.aerial)
        layout.addLayout(form)

        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Start analysis")
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.resize(380, 480)

    def green_types(self):
        return [
            self.list_widget.item(i).text()
            for i in range(self.list_widget.count())
            if self.list_widget.item(i).checkState() == Qt.CheckState.Checked
        ]


# =============================================================================
# 3. Small helpers
# =============================================================================
def run(algorithm, params):
    """Run a processing algorithm and return the result as temporary layer."""
    params["OUTPUT"] = "TEMPORARY_OUTPUT"
    return processing.run(algorithm, params)["OUTPUT"]


def total_hectares(layer):
    return sum(f.geometry().area() for f in layer.getFeatures()) / 10_000


def fill_symbol(fill, outline="0,0,0,0", width="0", style="solid", outline_style="solid"):
    return QgsFillSymbol.createSimple({
        "color": fill,
        "outline_color": outline,
        "outline_width": width,
        "style": style,
        "outline_style": outline_style,
    })


def add_labels(layer, expression, size=9, color="#000000"):
    text_format = QgsTextFormat()
    text_format.setFont(QFont("Sans Serif", size, QFont.Weight.Bold))
    text_format.setSize(size)
    text_format.setColor(QColor(color))
    halo = QgsTextBufferSettings()
    halo.setEnabled(True)
    halo.setSize(1)
    halo.setColor(QColor("white"))
    text_format.setBuffer(halo)

    settings = QgsPalLayerSettings()
    settings.isExpression = True
    settings.fieldName = expression
    settings.setFormat(text_format)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)


# =============================================================================
# 4. The analysis
# =============================================================================
def main():
    answer = QMessageBox.question(
        iface.mainWindow(),
        TITLE,
        "This script checks which residential areas in Dortmund are\n"
        "NOT within walking distance of a green space.\n\n"
        "Do you want to start?",
    )
    if answer != QMessageBox.StandardButton.Yes:
        return

    source = find_land_use_layer()
    if source is None:
        QMessageBox.warning(iface.mainWindow(), TITLE, "No land-use data found - script stopped.")
        return

    # --- Ask the user for the settings ------------------------------------
    field_index = source.fields().indexOf(LAND_USE_FIELD)
    land_use_types = sorted(v for v in source.uniqueValues(field_index) if v)
    dialog = SettingsDialog(land_use_types, iface.mainWindow())
    if not dialog.exec():
        return

    green_types = dialog.green_types()
    distance = dialog.distance.value()
    min_size_m2 = dialog.min_size.value() * 10_000
    if not green_types:
        QMessageBox.warning(iface.mainWindow(), TITLE, "Please select at least one green land-use type.")
        return

    progress = QProgressDialog("Starting ...", None, 0, 6, iface.mainWindow())
    progress.setWindowTitle(TITLE)
    progress.setWindowModality(Qt.WindowModality.WindowModal)
    progress.setMinimumDuration(0)

    def step(number, text):
        progress.setValue(number)
        progress.setLabelText(text)
        QApplication.processEvents()  # keep QGIS responsive and update the dialog

    # --- Step 1: create a new layer with the green spaces ------------------
    step(1, "Creating green space layer ...")
    green_list = ", ".join(f"'{t}'" for t in green_types)
    green = run("native:extractbyexpression", {
        "INPUT": source,
        "EXPRESSION": f'"{LAND_USE_FIELD}" IN ({green_list})',
    })
    green = run("native:reprojectlayer", {"INPUT": green, "TARGET_CRS": TARGET_CRS})
    if min_size_m2 > 0:
        green = run("native:extractbyexpression", {"INPUT": green, "EXPRESSION": f"$area >= {min_size_m2}"})
    green.setName("Green spaces")

    # --- Step 2: residential areas -----------------------------------------
    step(2, "Extracting residential areas ...")
    residential_list = ", ".join(f"'{t}'" for t in RESIDENTIAL_TYPES)
    residential = run("native:extractbyexpression", {
        "INPUT": source,
        "EXPRESSION": f'"{LAND_USE_FIELD}" IN ({residential_list})',
    })
    residential = run("native:reprojectlayer", {"INPUT": residential, "TARGET_CRS": TARGET_CRS})
    residential.setName("Residential areas")

    # --- Step 3: walking-distance zone around the green spaces -------------
    step(3, f"Calculating {distance} m walking distance zone ...")
    zone = run("native:buffer", {
        "INPUT": green,
        "DISTANCE": distance,
        "SEGMENTS": 8,
        "DISSOLVE": True,
    })
    zone.setName(f"Within {distance} m of green space")

    # --- Step 4: residential areas outside the zone ------------------------
    step(4, "Finding underserved residential areas ...")
    # Performance trick: one huge zone polygon makes the difference very slow.
    # Cut it into many small pieces first - same result, much faster.
    zone_pieces = run("native:subdivide", {"INPUT": zone, "MAX_NODES": 256})
    zone_pieces = run("native:multiparttosingleparts", {"INPUT": zone_pieces})
    underserved = run("native:difference", {"INPUT": residential, "OVERLAY": zone_pieces})
    underserved = run("native:dissolve", {"INPUT": underserved})
    underserved = run("native:multiparttosingleparts", {"INPUT": underserved})
    underserved = run("native:fieldcalculator", {
        "INPUT": underserved,
        "FIELD_NAME": "area_ha",
        "FIELD_TYPE": 0,  # 0 = decimal number
        "FIELD_LENGTH": 10,
        "FIELD_PRECISION": 2,
        "FORMULA": "round($area / 10000, 2)",
    })
    underserved = run("native:extractbyexpression", {"INPUT": underserved, "EXPRESSION": '"area_ha" >= 0.05'})
    underserved.setName("Underserved residential areas")

    # --- Step 5: styling and labels ----------------------------------------
    step(5, "Styling the result ...")

    # Green spaces: one shade of green per land-use type
    categories = [
        QgsRendererCategory(t, fill_symbol(GREEN_COLORS.get(t, "#5aa05a")), t) for t in green_types
    ]
    green.setRenderer(QgsCategorizedSymbolRenderer(LAND_USE_FIELD, categories))
    green.setOpacity(0.9)

    # Walking-distance zone: light green with a dashed border
    zone.setRenderer(QgsSingleSymbolRenderer(
        fill_symbol("127,191,77,70", outline="#2d6a2e", width="0.6", outline_style="dash")
    ))

    # Residential areas: neutral grey
    residential.setRenderer(QgsSingleSymbolRenderer(fill_symbol("#d9d9d9", outline="#b0b0b0", width="0.1")))

    # Underserved areas: graduated by size, the bigger the redder
    graduated = QgsGraduatedSymbolRenderer("area_ha")
    graduated.setSourceSymbol(fill_symbol("#ff0000", outline="#7a0000", width="0.2"))
    graduated.setClassificationMethod(QgsClassificationJenks())
    graduated.updateClasses(underserved, 5)
    graduated.updateColorRamp(QgsGradientColorRamp(QColor("#fee08b"), QColor("#b2182b")))
    underserved.setRenderer(graduated)

    # Label only the bigger underserved areas with their size
    add_labels(
        underserved,
        "CASE WHEN \"area_ha\" >= 2 THEN format_number(\"area_ha\", 1) || ' ha' END",
        size=9,
        color="#7a0000",
    )

    # --- Step 6: add everything to the map in a layer group ----------------
    step(6, "Adding layers to the map ...")
    project = QgsProject.instance()
    project.setCrs(QgsCoordinateReferenceSystem(TARGET_CRS))
    root = project.layerTreeRoot()
    group = root.insertGroup(0, f"Green space analysis ({distance} m)")

    for layer in [underserved, green, zone, residential]:  # top to bottom
        project.addMapLayer(layer, False)  # False = don't add to the layer tree yet
        group.addLayer(layer)

    if dialog.aerial.isChecked():
        wms = QgsRasterLayer(
            "url=https://www.wms.nrw.de/geobasis/wms_nw_dop&layers=nw_dop_rgb&styles=&format=image/jpeg&crs=EPSG:25832",
            "NRW aerial image",
            "wms",
        )
        if wms.isValid():
            wms.setOpacity(0.6)
            project.addMapLayer(wms, False)
            group.addLayer(wms)

    canvas = iface.mapCanvas()
    canvas.setExtent(residential.extent())
    canvas.refresh()
    progress.close()

    # --- Summary -------------------------------------------------------------
    residential_ha = total_hectares(residential)
    underserved_ha = total_hectares(underserved)
    served_share = 100 * (1 - underserved_ha / residential_ha) if residential_ha else 0
    largest = max(underserved.getFeatures(), key=lambda f: f["area_ha"], default=None)

    text = (
        f"<h3>Result for {distance} m walking distance</h3>"
        f"<p>Green spaces: <b>{green.featureCount()}</b> "
        f"({total_hectares(green):,.0f} ha)<br>"
        f"Residential area: <b>{residential_ha:,.0f} ha</b></p>"
        f"<p style='font-size:14pt'><b>{served_share:.1f} %</b> of the residential area "
        f"is within {distance} m of a green space.</p>"
        f"<p>Underserved: <b>{underserved_ha:,.0f} ha</b> in {underserved.featureCount()} areas"
    )
    if largest is not None:
        text += f"<br>Largest underserved area: <b>{largest['area_ha']:.1f} ha</b>"
    text += "</p><p>Zoom to the largest underserved area?</p>"

    answer = QMessageBox.question(iface.mainWindow(), TITLE, text)
    if answer == QMessageBox.StandardButton.Yes and largest is not None:
        underserved.selectByIds([largest.id()])
        canvas.zoomToSelected(underserved)
        canvas.zoomByFactor(3)  # a bit of context around it
        canvas.refresh()


main()
