"""TyronDoki desktop application entry point."""
import sys
from pathlib import Path

from PySide6.QtGui import QAction
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QLabel, QMainWindow, QMessageBox,
    QVBoxLayout, QWidget, QInputDialog, QStackedWidget, QHBoxLayout,
    QPushButton
)

from project.manager import create_project, open_project
from editors.character_manager import CharacterManager


class TyronDokiWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("TyronDoki — Doki Doki Mod Development Studio")
        self.resize(1100, 720)
        self.project_path = None

        central = QWidget()
        outer = QVBoxLayout(central)
        outer.setContentsMargins(22, 18, 22, 18)
        outer.setSpacing(14)

        header = QHBoxLayout()
        brand = QVBoxLayout()
        title = QLabel("TyronDoki")
        title.setObjectName("title")
        subtitle = QLabel("DOKI DOKI MOD DEVELOPMENT STUDIO")
        subtitle.setObjectName("subtitle")
        brand.addWidget(title)
        brand.addWidget(subtitle)
        header.addLayout(brand)
        header.addStretch()
        self.project_label = QLabel("No project open")
        self.project_label.setObjectName("projectLabel")
        header.addWidget(self.project_label)
        outer.addLayout(header)

        self.pages = QStackedWidget()
        welcome = QWidget()
        welcome_layout = QVBoxLayout(welcome)
        welcome_layout.addStretch()
        welcome_title = QLabel("Create something lovely.")
        welcome_title.setObjectName("welcomeTitle")
        welcome_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_subtitle = QLabel("Start a project or open an existing TyronDoki project.")
        welcome_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_layout.addWidget(welcome_title)
        welcome_layout.addWidget(welcome_subtitle)
        welcome_layout.addStretch()
        self.characters_page = CharacterManager()
        self.pages.addWidget(welcome)
        self.pages.addWidget(self.characters_page)
        outer.addWidget(self.pages, 1)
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

        view_menu = self.menuBar().addMenu("&View")
        characters_action = QAction("Character Manager", self)
        characters_action.triggered.connect(self.show_characters)
        view_menu.addAction(characters_action)

        self.setStyleSheet("""
            QMainWindow, QWidget { background: #fffafd; color: #57394a; }
            QLabel#title { font-size: 32px; font-weight: 800; color: #c45d8c; }
            QLabel#subtitle { font-size: 10px; font-weight: 700; letter-spacing: 2px; color: #a77b91; }
            QLabel#projectLabel { background: #fff0f6; border: 1px solid #f0d5e2; border-radius: 10px; padding: 9px 14px; color: #89566f; }
            QLabel#welcomeTitle { font-size: 30px; font-weight: 700; color: #c45d8c; }
            QMenuBar { background: #f9e7ef; padding: 7px; color: #57394a; }
            QMenuBar::item:selected, QMenu::item:selected { background: #f3d5e3; }
            QMenu { background: #fffafd; color: #57394a; }
        """)

    def show_characters(self):
        if not self.project_path:
            QMessageBox.information(self, "Open a project", "Create or open a project before opening the Character Manager.")
            return
        self.characters_page.set_project(self.project_path)
        self.pages.setCurrentWidget(self.characters_page)

    def _project_opened(self, path, name):
        self.project_path = Path(path)
        self.project_label.setText(f"Project: {name}")
        self.characters_page.set_project(self.project_path)
        self.pages.setCurrentWidget(self.characters_page)

    def new_project(self):
        parent = QFileDialog.getExistingDirectory(self, "Choose a location for your project")
        if not parent:
            return
        name, ok = QInputDialog.getText(self, "New Project", "Project name:")
        if not ok:
            return
        try:
            path = create_project(Path(parent), name)
            self._project_opened(path, path.name)
            QMessageBox.information(self, "Project created", f"Created project at:\\n{path}")
        except (OSError, ValueError) as exc:
            QMessageBox.critical(self, "Could not create project", str(exc))

    def open_existing_project(self):
        folder = QFileDialog.getExistingDirectory(self, "Select a TyronDoki project")
        if not folder:
            return
        try:
            project = open_project(Path(folder))
            self._project_opened(project["path"], project["name"])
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
