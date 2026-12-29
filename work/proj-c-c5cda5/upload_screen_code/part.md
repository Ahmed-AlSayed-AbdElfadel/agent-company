```python
import sys
import os
import unittest
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QProgressBar, QFileDialog
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal

class FileProcessorThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(bool, str)

    def __init__(self, file_path):
        super().__init__()
        self.file_path = file_path

    def run(self):
        try:
            if not self.file_path.lower().endswith('.csv'):
                self.finished.emit(False, "Error: Invalid file format. Must be a CSV file.")
                return
            
            for i in range(1, 101):
                self.msleep(10)
                self.progress.emit(i)
            
            self.finished.emit(True, "Success: File uploaded and processed successfully!")
        except Exception as e:
            self.finished.emit(False, str(e))

class DropZoneWidget(QLabel):
    fileDropped = pyqtSignal(str)

    def __init__(self):
        super().__init__()
        self.setText("Drag and drop CSV file here\nor")
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setStyleSheet("""
            QLabel {
                border: 2px dashed #aaa;
                border-radius: 8px;
                background-color: #f9f9f9;
                color: #555;
                font-size: 14px;
                min-height: 150px;
            }
        """)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            self.fileDropped.emit(file_path)

class UploadScreen(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Upload Supplier Price File")
        self.resize(450, 350)
        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        self.title_label = QLabel("Upload Supplier Price CSV")
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.title_label)

        self.drop_zone = DropZoneWidget()
        self.drop_zone.fileDropped.connect(self.handle_file_selection)
        layout.addWidget(self.drop_zone)

        self.browse_btn = QPushButton("Browse Files")
        self.browse_btn.clicked.connect(self.open_file_dialog)
        layout.addWidget(self.browse_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)

        self.status_label = QLabel("Status: Waiting for file selection")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

    def open_file_dialog(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open CSV File", "", "CSV Files (*.csv)")
        if file_path:
            self.handle_file_selection(file_path)

    def handle_file_selection(self, file_path):
        self.status_label.setText(f"Status: Processing {os.path.basename(file_path)}...")
        self.progress_bar.setValue(0)
        self.progress_bar.show()

        self.thread = FileProcessorThread(file_path)
        self.thread.progress.connect(self.progress_bar.setValue)
        self.thread.finished.connect(self.on_processing_finished)
        self.thread.start()

    def on_processing_finished(self, success, message):
        self.status_label.setText(f"Status: {message}")
        if not success:
            self.progress_bar.hide()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = UploadScreen()
    window.show()
    sys.exit(app.exec())
```

```python
import sys
import unittest
from PyQt6.QtWidgets import QApplication
from part import UploadScreen, DropZoneWidget

app = QApplication(sys.argv) if not QApplication.instance() else QApplication.instance()

class TestUploadScreen(unittest.TestCase):
    def setUp(self):
        self.window = UploadScreen()

    def tearDown(self):
        self.window.close()

    def test_initial_state(self):
        self.assertEqual(self.window.status_label.text(), "Status: Waiting for file selection")
        self.assertEqual(self.window.progress_bar.value(), 0)
        self.assertFalse(self.window.progress_bar.isVisible())

    def test_drop_zone_and_error_handling(self):
        self.window.handle_file_selection("invalid_file.txt")
        self.assertIn("Error", self.window.status_label.text())

    def test_success_flow_simulation(self):
        self.window.on_processing_finished(True, "Success: File uploaded and processed successfully!")
        self.assertIn("Success", self.window.status_label.text())

if __name__ == '__main__':
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
```
