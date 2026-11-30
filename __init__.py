"""
Entry point of the plugin.

QGIS imports this package and calls classFactory(iface) once when the plugin
is loaded. All it has to do is return an instance of the plugin class.
"""


def classFactory(iface):
    """Create the plugin. `iface` is the QGIS interface (QgisInterface)."""
    from .plugin import WorkshopPlugin

    return WorkshopPlugin(iface)
