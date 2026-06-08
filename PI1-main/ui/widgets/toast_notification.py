"""Notificação de feedback (correto/errado) que aparece e desaparece automaticamente."""
from PyQt6.QtWidgets import QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont


class ToastNotification(QLabel):
    """
    Label flutuante posicionada na parte inferior do widget pai.
    Aparece com show_message() e some após 1.4s.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setFixedHeight(36)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.hide()

        self._timer = QTimer(self)
        self._timer.setSingleShot(True)
        self._timer.timeout.connect(self.hide)

    def show_message(self, text: str, error: bool = False):
        bg = '#C8001E' if error else '#166534'
        self.setText(text)
        self.setStyleSheet(
            f'background:{bg};color:white;border-radius:18px;'
            f'padding:0 20px;font-size:12px;font-weight:600;'
        )
        self.adjustSize()
        self.setFixedHeight(36)

        # Centraliza na parte inferior do pai
        if self.parent():
            pw = self.parent().width()
            ph = self.parent().height()
            w = max(self.sizeHint().width() + 40, 160)
            self.setFixedWidth(w)
            self.move((pw - w) // 2, ph - 56)

        self.raise_()
        self.show()
        self._timer.start(1400)
