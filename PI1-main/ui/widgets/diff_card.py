"""Card de seleção de dificuldade com hover animado."""
from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QGraphicsDropShadowEffect
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor, QCursor


_STYLE_BASE = """
QFrame#diffCard {{
    background: white;
    border-radius: 20px;
    border: 1px solid #E8E2D8;
}}
"""

_STYLE_HOVER = """
QFrame#diffCard {{
    background: white;
    border-radius: 20px;
    border: 1px solid {accent};
}}
"""


class DiffCard(QFrame):
    clicked = pyqtSignal(str)  # emite o db_key da dificuldade ('facil', 'medio', 'dificil')

    # accent_color, icon_bg, level_label, title, description, time_str, db_key
    CONFIGS = {
        'facil': {
            'accent':  '#166534',
            'icon_bg': '#DCFCE7',
            'level':   'Nível 01',
            'title':   'Fácil',
            'desc':    'Identificação básica de vidrarias e utensílios comuns do laboratório.',
            'time':    '25s por questão',
        },
        'medio': {
            'accent':  '#92400E',
            'icon_bg': '#FEF3C7',
            'level':   'Nível 02',
            'title':   'Médio',
            'desc':    'Associação entre materiais e suas funções no laboratório de química.',
            'time':    '20s por questão',
        },
        'dificil': {
            'accent':  '#C8001E',
            'icon_bg': '#FBE8EC',
            'level':   'Nível 03',
            'title':   'Difícil',
            'desc':    'Sistemas experimentais: filtração, destilação, extração e mais.',
            'time':    '15s por questão',
        },
    }

    def __init__(self, db_key: str, parent=None):
        super().__init__(parent)
        cfg = self.CONFIGS[db_key]
        self._db_key = db_key
        self._accent = cfg['accent']

        self.setObjectName('diffCard')
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setStyleSheet(_STYLE_BASE.format(accent=self._accent))

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(16)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(28, 25, 23, 18))
        self.setGraphicsEffect(shadow)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(6)

        # Icon circle
        icon_wrap = QFrame()
        icon_wrap.setFixedSize(42, 42)
        icon_wrap.setStyleSheet(
            f"QFrame {{ background:{cfg['icon_bg']}; border-radius:11px; border:none; }}"
        )
        icon_layout = QVBoxLayout(icon_wrap)
        icon_layout.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(self._difficulty_glyph(db_key))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet(f"color:{self._accent};font-size:18px;background:transparent;")
        icon_layout.addWidget(icon_lbl)

        level_lbl = QLabel(cfg['level'])
        level_lbl.setStyleSheet(
            "color:#A8A29E;font-size:10px;font-weight:700;"
            "letter-spacing:0.5px;background:transparent;"
        )

        title_lbl = QLabel(cfg['title'])
        title_lbl.setStyleSheet(
            "color:#1C1917;font-family:'Playfair Display','Georgia',serif;"
            "font-size:20px;font-weight:700;background:transparent;"
        )

        desc_lbl = QLabel(cfg['desc'])
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet(
            "color:#A8A29E;font-size:12px;line-height:1.5;background:transparent;"
        )

        pill = QLabel(f"  {cfg['time']}")
        pill.setStyleSheet(
            f"background:#F5F1EB;color:#A8A29E;border-radius:99px;"
            f"padding:3px 10px;font-size:10px;font-weight:600;"
        )
        pill.setFixedHeight(22)

        layout.addWidget(icon_wrap)
        layout.addSpacing(4)
        layout.addWidget(level_lbl)
        layout.addWidget(title_lbl)
        layout.addWidget(desc_lbl)
        layout.addSpacing(4)
        layout.addWidget(pill)

    @staticmethod
    def _difficulty_glyph(key: str) -> str:
        return {'facil': '◉', 'medio': '✦', 'dificil': '★'}[key]

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self._db_key)
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self.setStyleSheet(_STYLE_HOVER.format(accent=self._accent))
        if self.graphicsEffect():
            self.graphicsEffect().setBlurRadius(28)
            self.graphicsEffect().setColor(QColor(28, 25, 23, 26))
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setStyleSheet(_STYLE_BASE.format(accent=self._accent))
        if self.graphicsEffect():
            self.graphicsEffect().setBlurRadius(16)
            self.graphicsEffect().setColor(QColor(28, 25, 23, 18))
        super().leaveEvent(event)
