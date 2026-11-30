"""
The plugin class: QGIS calls initGui() when the plugin is loaded and
unload() when it is unloaded (e.g. by the Plugin Reloader).

You usually do not need to change much here. The interesting part for the
workshop is in workshop_dialog.py.
"""

import os

from qgis.PyQt.QtGui import QIcon

# QAction moved from QtWidgets (Qt5 / QGIS 3) to QtGui (Qt6 / QGIS 4).
# This import works in both versions.
try:
    from qgis.PyQt.QtGui import QAction  # QGIS 4 (Qt6)
except ImportError:
    from qgis.PyQt.QtWidgets import QAction  # QGIS 3 (Qt5)

from .workshop_dialog import WorkshopDialog

PLUGIN_DIR = os.path.dirname(__file__)


class WorkshopPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.action = None
        self.dialog = None
        # Text shown in the "Plugins" menu and as toolbar tooltip
        self.menu_name = "&My First Plugin"

    def initGui(self):
        """Create the toolbar button and the menu entry."""
        icon = QIcon(os.path.join(PLUGIN_DIR, "icon.svg"))
        self.action = QAction(icon, "Open Workshop Dialog", self.iface.mainWindow())
        self.action.triggered.connect(self.run)

        self.iface.addToolBarIcon(self.action)
        self.iface.addPluginToMenu(self.menu_name, self.action)

    def unload(self):
        """Remove everything initGui() added - important for the Reloader!"""
        self.iface.removePluginMenu(self.menu_name, self.action)
        self.iface.removeToolBarIcon(self.action)
        if self.dialog is not None:
            self.dialog.close()
            self.dialog.deleteLater()
            self.dialog = None

    def run(self):
        """Called when the toolbar button / menu entry is clicked."""
        if self.dialog is None:
            self.dialog = WorkshopDialog(self.iface, self.iface.mainWindow())
        self.dialog.show()
        self.dialog.raise_()
        self.dialog.activateWindow()
