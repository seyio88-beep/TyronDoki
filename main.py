"""TyronDoki desktop application entry point."""
import sys
from pathlib import Path

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QApplication, QFileDialog, QLabel, QMainWindow, QMessageBox, QVBoxLayout, QWidget, QInputDialog

from project.manager import create_project, open_project


class TyronDokiWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TyronDoki")
        self.resize(960, 640)
        self.project_path = None

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addStretch()
        title = QLabel("TyronDoki")
        title.setObjectName("title")
        subtitle = QLabel("Doki Doki Mod Development Studio")
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
        self.setCentralWidget(central)

        menu = self.menuBar().addMenu("&File")
        new_action = QAction("New Project…", self)
        new_action.triggered.connect(self.new_project)
        menu.addAction(new_action)
        open_action = QAction("Open Project…", self)
        open_action.triggered.connect(self.open_existing_project)
        menu.addAction(open_action)
        menu.addSeparator()
        menu.addAction("Exit", self.close)

        self.setStyleSheet("""
            QMainWindow { background: #fff7fb; }
            QLabel { color: #57394a; }
            QLabel#title { font-size: 34px; font-weight: 700; color: #c45d8c; }
            QLabel#subtitle { font-size: 14px; color: #896b7b; }
            QMenuBar { background: #f5e3ed; padding: 5px; }
            QMenu { background: #fff7fb; }
        """)

    def new_project(self):
        parent = QFileDialog.getExistingDirectory(self, "Choose a location for your project")
        if not parent:
            return
        name, ok = QInputDialog.getText(self, "New Project", "Project name:")
        if not ok:
            return
        try:
            self.project_path = create_project(Path(parent), name)
            QMessageBox.information(self, "Project created", f"Created project at:\n{self.project_path}")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not create project", str(exc))

    def open_existing_project(self):
        folder = QFileDialog.getExistingDirectory(self, "Select a TyronDoki project")
        if not folder:
            return
        try:
            project = open_project(Path(folder))
            self.project_path = project["path"]
            QMessageBox.information(self, "Project opened", f"Opened: {project['name']}")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not open project", str(exc))


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("TyronDoki")
    window = TyronDokiWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
