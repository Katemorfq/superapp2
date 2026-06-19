from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout,
                               QListWidget, QStackedWidget)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SuperApp")
        self.resize(950, 600)
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        self.list = QListWidget()
        self.list.setFixedWidth(150)
        self.stack = QStackedWidget()
        layout.addWidget(self.list)
        layout.addWidget(self.stack)
        self.list.currentRowChanged.connect(
            lambda idx: self.stack.setCurrentIndex(idx))

    def add_utility(self, widget):
        self.stack.addWidget(widget)
        self.list.addItem(widget.utility_name)