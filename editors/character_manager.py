"""Pink-and-white character library for TyronDoki."""
import json
import re
import shutil
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QDialog, QDialogButtonBox, QFileDialog,
    QFormLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
    QListWidgetItem, QMessageBox, QPushButton, QVBoxLayout, QWidget
)

from editors.characters import create_character, load_character

STOCK_IDS = {"monika", "yuri", "sayori", "natsuki"}


class CharacterDialog(QDialog):
    def __init__(self, parent=None, initial=None):
        super().__init__(parent)
        self.setWindowTitle("Character details")
        self.setMinimumWidth(360)
        self.color = (initial or {}).get("color", "#FF8FB1")
        layout = QVBoxLayout(self)
        form = QFormLayout()
        self.name_edit = QLineEdit((initial or {}).get("name", ""))
        self.id_edit = QLineEdit((initial or {}).get("id", ""))
        self.id_edit.setPlaceholderText("e.g. new_character")
        self.color_button = QPushButton(self.color)
        self.color_button.clicked.connect(self.choose_color)
        form.addRow("Character name", self.name_edit)
        form.addRow("Character ID", self.id_edit)
        form.addRow("Accent colour", self.color_button)
        layout.addLayout(form)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

    def choose_color(self):
        color = QColorDialog.getColor(parent=self, title="Choose character colour")
        if color.isValid():
            self.color = color.name()
            self.color_button.setText(self.color)

    def values(self):
        return self.name_edit.text().strip(), self.id_edit.text().strip(), self.color


class CharacterManager(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.project_path = None
        self.characters = []
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(16)

        sidebar = QWidget()
        sidebar.setObjectName("characterSidebar")
        sidebar.setFixedWidth(280)
        side = QVBoxLayout(sidebar)
        heading = QLabel("CHARACTER LIBRARY")
        heading.setObjectName("sectionHeading")
        side.addWidget(heading)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(self.show_details)
        side.addWidget(self.list, 1)
        add_button = QPushButton("+  New character")
        add_button.clicked.connect(self.add_character)
        side.addWidget(add_button)
        root.addWidget(sidebar)

        panel = QWidget()
        details = QVBoxLayout(panel)
        self.name_label = QLabel("Choose a character")
        self.name_label.setObjectName("characterTitle")
        self.id_label = QLabel("Your project's characters will appear here.")
        self.enabled_check = QCheckBox("Character enabled in this project")
        self.enabled_check.toggled.connect(self.set_enabled)
        self.enabled_check.setEnabled(False)
        details.addWidget(self.name_label)
        details.addWidget(self.id_label)
        details.addWidget(self.enabled_check)
        details.addSpacing(12)
        self.color_label = QLabel("Accent colour: —")
        details.addWidget(self.color_label)
        details.addStretch()
        actions = QHBoxLayout()
        self.edit_button = QPushButton("Edit details")
        self.edit_button.clicked.connect(self.edit_character)
        self.import_button = QPushButton("Import .chr")
        self.import_button.clicked.connect(self.import_character)
        self.export_button = QPushButton("Export .chr")
        self.export_button.clicked.connect(self.export_character)
        self.delete_button = QPushButton("Delete custom character")
        self.delete_button.clicked.connect(self.delete_character)
        for button in (self.edit_button, self.import_button, self.export_button, self.delete_button):
            actions.addWidget(button)
        details.addLayout(actions)
        root.addWidget(panel, 1)
        self.setStyleSheet("""
            QWidget { color: #57394a; }
            QWidget#characterSidebar { background: #fff0f6; border: 1px solid #f0d5e2; border-radius: 12px; }
            QLabel#sectionHeading { color: #a64d78; font-size: 11px; font-weight: 700; letter-spacing: 1px; }
            QLabel#characterTitle { color: #c45d8c; font-size: 26px; font-weight: 700; }
            QListWidget { background: #fffafd; border: 1px solid #f0d5e2; border-radius: 8px; padding: 5px; }
            QListWidget::item { padding: 10px; border-radius: 6px; }
            QListWidget::item:selected { background: #f6dce9; color: #57394a; }
            QPushButton { background: #f3d5e3; border: 1px solid #e8bfd1; border-radius: 8px; padding: 9px 12px; }
            QPushButton:hover { background: #edc4d7; }
            QPushButton:disabled { color: #b9a6b0; background: #f7f1f4; }
            QCheckBox { spacing: 8px; }
        """)
        self._selectable_buttons = [self.edit_button, self.export_button, self.delete_button]
        self._set_selection_enabled(False)

    def _set_selection_enabled(self, enabled):
        for button in self._selectable_buttons:
            button.setEnabled(enabled)

    def set_project(self, project_path):
        self.project_path = Path(project_path)
        (self.project_path / "characters.chrs").mkdir(exist_ok=True)
        self.refresh()

    def refresh(self, select_id=None):
        self.list.clear()
        self.characters = []
        if not self.project_path:
            return
        library = self.project_path / "characters.chrs"
        for folder in sorted(library.glob("*.chr")):
            try:
                data = load_character(folder)
            except (OSError, ValueError, json.JSONDecodeError):
                continue
            self.characters.append((folder, data))
            item = QListWidgetItem(data.get("name", folder.stem))
            item.setData(Qt.ItemDataRole.UserRole, str(folder))
            if not data.get("enabled", True):
                item.setText(item.text() + "  (disabled)")
            self.list.addItem(item)
            if data.get("id") == select_id:
                self.list.setCurrentItem(item)
        if self.list.count() and self.list.currentRow() < 0:
            self.list.setCurrentRow(0)
        if not self.list.count():
            self.show_empty()

    def show_empty(self):
        self.name_label.setText("No characters yet")
        self.id_label.setText("Create a character or import an existing .chr folder.")
        self.color_label.setText("Accent colour: —")
        self.enabled_check.blockSignals(True)
        self.enabled_check.setChecked(False)
        self.enabled_check.blockSignals(False)
        self.enabled_check.setEnabled(False)
        self._set_selection_enabled(False)

    def selected(self):
        item = self.list.currentItem()
        if not item:
            return None
        folder = Path(item.data(Qt.ItemDataRole.UserRole))
        try:
            return folder, load_character(folder)
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            QMessageBox.warning(self, "Character could not be loaded", str(exc))
            return None

    def show_details(self, current, previous=None):
        if not current:
            self.show_empty()
            return
        selected = self.selected()
        if not selected:
            return
        folder, data = selected
        self.name_label.setText(data.get("name", folder.stem))
        self.id_label.setText("ID: " + data.get("id", folder.stem))
        self.color_label.setText("Accent colour: " + data.get("color", "not set"))
        self.enabled_check.blockSignals(True)
        self.enabled_check.setChecked(data.get("enabled", True))
        self.enabled_check.blockSignals(False)
        self.enabled_check.setEnabled(True)
        self._set_selection_enabled(True)
        self.delete_button.setEnabled(data.get("id") not in STOCK_IDS)

    def add_character(self):
        if not self.project_path:
            QMessageBox.information(self, "Open a project", "Create or open a project first.")
            return
        dialog = CharacterDialog(self)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        name, character_id, color = dialog.values()
        if not name:
            QMessageBox.warning(self, "Missing name", "Enter a character name.")
            return
        if not character_id:
            character_id = re.sub(r"[^a-z0-9_-]", "", name.lower().replace(" ", "_"))
        if not re.fullmatch(r"[a-z0-9_-]+", character_id):
            QMessageBox.warning(self, "Invalid ID", "Use lowercase letters, numbers, underscores or hyphens.")
            return
        try:
            folder = create_character(self.project_path / "characters.chrs", name, character_id)
            config = folder / "character.json"
            data = json.loads(config.read_text(encoding="utf-8"))
            data["color"] = color
            config.write_text(json.dumps(data, indent=2) + "\\n", encoding="utf-8")
            self.refresh(select_id=character_id)
        except (OSError, ValueError, FileExistsError) as exc:
            QMessageBox.warning(self, "Could not create character", str(exc))

    def set_enabled(self, enabled):
        selected = self.selected()
        if not selected:
            return
        folder, data = selected
        data["enabled"] = enabled
        (folder / "character.json").write_text(json.dumps(data, indent=2) + "\\n", encoding="utf-8")
        self.refresh(select_id=data.get("id"))

    def edit_character(self):
        selected = self.selected()
        if not selected:
            return
        folder, data = selected
        dialog = CharacterDialog(self, data)
        if dialog.exec() != QDialog.DialogCode.Accepted:
            return
        name, character_id, color = dialog.values()
        if not name or not re.fullmatch(r"[a-z0-9_-]+", character_id):
            QMessageBox.warning(self, "Invalid details", "Enter a name and an ID using lowercase letters, numbers, underscores or hyphens.")
            return
        if character_id != data.get("id") and (folder.parent / f"{character_id}.chr").exists():
            QMessageBox.warning(self, "ID already exists", "Another character already uses that ID.")
            return
        data.update({"name": name, "id": character_id, "color": color})
        new_folder = folder.parent / f"{character_id}.chr"
        try:
            (folder / "character.json").write_text(json.dumps(data, indent=2) + "\\n", encoding="utf-8")
            if new_folder != folder:
                folder.rename(new_folder)
            self.refresh(select_id=character_id)
        except OSError as exc:
            QMessageBox.warning(self, "Could not update character", str(exc))

    def import_character(self):
        if not self.project_path:
            QMessageBox.information(self, "Open a project", "Create or open a project first.")
            return
        source = QFileDialog.getExistingDirectory(self, "Select a .chr character folder")
        if not source:
            return
        source_path = Path(source)
        try:
            data = load_character(source_path)
            target = self.project_path / "characters.chrs" / source_path.name
            if target.exists():
                QMessageBox.warning(self, "Already exists", "A character with that folder name is already in this project.")
                return
            shutil.copytree(source_path, target)
            self.refresh(select_id=data.get("id"))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            QMessageBox.warning(self, "Import failed", str(exc))

    def export_character(self):
        selected = self.selected()
        if not selected:
            return
        folder, data = selected
        destination = QFileDialog.getExistingDirectory(self, "Choose export destination")
        if not destination:
            return
        target = Path(destination) / folder.name
        if target.exists():
            QMessageBox.warning(self, "Already exists", "That destination already contains this character.")
            return
        try:
            shutil.copytree(folder, target)
            QMessageBox.information(self, "Export complete", f"Exported {data.get('name', folder.stem)}.")
        except OSError as exc:
            QMessageBox.warning(self, "Export failed", str(exc))

    def delete_character(self):
        selected = self.selected()
        if not selected:
            return
        folder, data = selected
        if data.get("id") in STOCK_IDS:
            QMessageBox.information(self, "Built-in character", "Built-in DDLC character folders are protected. Disable them instead.")
            return
        answer = QMessageBox.question(self, "Delete character", f"Delete custom character '{data.get('name', folder.stem)}'? This cannot be undone.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        try:
            shutil.rmtree(folder)
            self.refresh()
        except OSError as exc:
            QMessageBox.warning(self, "Delete failed", str(exc))
