"""
Botão de alternativa para o jogo.
Exibe a letra (A/B/C/D), o texto da opção e muda de visual
conforme o estado: normal, correto, errado ou eliminado.
"""
from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel, QSizePolicy
from PyQt6.QtCore import Qt


_BASE = (
    "QPushButton { background-color: white; border: 1.5px solid #E8E2D8;"
    " border-radius: 14px; padding: 0px; text-align: left; }"
    " QPushButton:hover { border-color: #243438; background-color: #F5F1EB; }"
)

_CORRECT = (
    "QPushButton { background-color: #DCFCE7; border: 2px solid #166534;"
    " border-radius: 14px; padding: 0px; }"
)

_WRONG = (
    "QPushButton { background-color: #FBE8EC; border: 2px solid #C8001E;"
    " border-radius: 14px; padding: 0px; }"
)

_ELIMINATED = (
    "QPushButton:disabled { background-color: #F5F1EB; border: 1.5px solid #E8E2D8;"
    " border-radius: 14px; }"
)


class OptionButton(QPushButton):
    def __init__(self, letter: str, parent=None):
        super().__init__(parent)
        self.letter = letter
        self.setMinimumHeight(52)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 16, 10)
        layout.setSpacing(10)

        self._ltr = QLabel(letter)
        self._ltr.setFixedSize(28, 28)
        self._ltr.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._ltr.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self._txt = QLabel()
        self._txt.setWordWrap(True)
        self._txt.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        layout.addWidget(self._ltr)
        layout.addWidget(self._txt, 1)

        self.reset()

    def _ltr_style(self, bg: str, fg: str):
        self._ltr.setStyleSheet(
            f"background:{bg};color:{fg};border-radius:7px;"
            f"font-size:11px;font-weight:700;"
        )

    def setText(self, text: str):
        self._txt.setText(text)

    def reset(self):
        self.setEnabled(True)
        self.setStyleSheet(_BASE)
        self._ltr_style('#F5F1EB', '#44403C')
        self._txt.setStyleSheet(
            "background:transparent;color:#1C1917;font-size:13px;font-weight:400;"
        )

    def mark_correct(self):
        self.setStyleSheet(_CORRECT)
        self._ltr_style('#166534', 'white')
        self._txt.setStyleSheet(
            "background:transparent;color:#166534;font-size:13px;font-weight:600;"
        )

    def mark_wrong(self):
        self.setStyleSheet(_WRONG)
        self._ltr_style('#C8001E', 'white')
        self._txt.setStyleSheet(
            "background:transparent;color:#C8001E;font-size:13px;font-weight:600;"
        )

    def mark_eliminated(self):
        self.setEnabled(False)
        self.setStyleSheet(_ELIMINATED)
        self._ltr_style('#E8E2D8', '#A8A29E')
        self._txt.setStyleSheet(
            "background:transparent;color:#A8A29E;font-size:13px;"
        )
