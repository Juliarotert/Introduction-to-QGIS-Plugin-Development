# Funktioniert in QGIS 3 und QGIS 4 (qgis.PyQt wählt automatisch PyQt5 bzw. PyQt6)
from qgis.PyQt.QtWidgets import QDialog, QLineEdit, QMessageBox, QPushButton, QVBoxLayout

# Beispiel für PyQt Code (für die Arbeit ohne Qt-Designer)
# Dialog-Fenster direkt in PyQt geschrieben
class MeinDialog(QDialog):

  def __init__(self, parent=None):
    super().__init__(parent)
    self.setWindowTitle("Mein QGIS-Dialog")

    # Zweites Element (Textfeld) + Button anlegen
    self.eingabe = QLineEdit(placeholderText="Layer-Name eingeben...")
    self.button = QPushButton("Ausführen")

    # Klick-Event mit eigener Methode verbinden
    self.button.clicked.connect(self.aktion_starten)

    # Elemente vertikal im Dialog anordnen
    layout = QVBoxLayout(self)
    layout.addWidget(self.eingabe)
    layout.addWidget(self.button)

  def aktion_starten(self):
    text = self.eingabe.text() or "Unbenannt"
    QMessageBox.information(self, "Ergebnis", f"Eingabe: {text}")