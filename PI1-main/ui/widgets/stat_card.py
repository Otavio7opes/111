"""Card reutilizável para exibir uma estatística (valor + rótulo)."""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt


class StatCard(QFrame):
    def __init__(self, value: str, label: str, value_color: str = '#1C1917', parent=None):
        super().__init__(parent)
        self.setStyleSheet(
            'QFrame { background: white; border-radius: 12px;'
            ' border: 1px solid #E8E2D8; }'
        )

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(2)

        self._val = QLabel(value)
        self._val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._val.setStyleSheet(
            f"background:transparent; color:{value_color};"
            f" font-family:'Playfair Display','Georgia',serif;"
            f" font-size:22px; font-weight:700;"
        )

        self._lbl = QLabel(label.upper())
        self._lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._lbl.setStyleSheet(
            "background:transparent; color:#A8A29E;"
            " font-size:10px; font-weight:700; letter-spacing:0.5px;"
        )

        layout.addWidget(self._val)
        layout.addWidget(self._lbl)

    def update(self, value: str, label: str = None):
        self._val.setText(value)
        if label:
            self._lbl.setText(label.upper())
