from PySide6.QtWidgets import QWidget

class BaseUtility(QWidget):
    def __init__(self, name: str):
        super().__init__()
        self.utility_name = name