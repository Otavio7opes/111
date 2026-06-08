"""Faixa vermelha do topo da tela Home com nome do aluno e estatísticas."""
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen


class HeroStrip(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(120)
        self.setStyleSheet(
            'QFrame { background-color: #C8001E; border-radius: 20px; border: none; }'
        )

        root = QHBoxLayout(self)
        root.setContentsMargins(28, 22, 28, 22)
        root.setSpacing(0)

        # --- Lado esquerdo: saudação + nome ---
        left = QVBoxLayout()
        left.setSpacing(4)

        self._eyebrow = QLabel('Bem-vindo de volta')
        self._eyebrow.setStyleSheet(
            'background:transparent;color:rgba(255,255,255,150);'
            'font-size:10px;font-weight:600;letter-spacing:0.6px;'
        )

        self._name = QLabel('Aluno')
        self._name.setStyleSheet(
            "background:transparent;color:white;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:28px;font-weight:700;letter-spacing:-0.5px;"
        )

        self._sub = QLabel('Pronto para identificar materiais de laboratório?')
        self._sub.setStyleSheet(
            'background:transparent;color:rgba(255,255,255,150);font-size:11px;'
        )

        left.addWidget(self._eyebrow)
        left.addWidget(self._name)
        left.addWidget(self._sub)

        # --- Lado direito: stats ---
        right = QHBoxLayout()
        right.setSpacing(36)

        self._score_val  = QLabel('0')
        self._acc_val    = QLabel('0%')
        self._games_val  = QLabel('0')

        for val, lbl_text in [
            (self._score_val, 'Pontuação'),
            (self._acc_val,   'Acerto'),
            (self._games_val, 'Partidas'),
        ]:
            col = QVBoxLayout()
            col.setSpacing(2)
            val.setStyleSheet(
                "background:transparent;color:white;"
                "font-family:'Playfair Display','Georgia',serif;"
                "font-size:24px;font-weight:700;"
            )
            lbl = QLabel(lbl_text.upper())
            lbl.setStyleSheet(
                'background:transparent;color:rgba(255,255,255,140);'
                'font-size:9px;font-weight:700;letter-spacing:0.5px;'
            )
            col.addWidget(val)
            col.addWidget(lbl)
            right.addLayout(col)

        root.addLayout(left, 1)
        root.addLayout(right)

    def refresh(self, name: str, total_score: int, avg_accuracy: int, games: int):
        self._name.setText(name)
        self._score_val.setText(f'{total_score:,}'.replace(',', '.'))
        self._acc_val.setText(f'{avg_accuracy}%')
        self._games_val.setText(str(games))

    def paintEvent(self, event):
        """Desenha os círculos decorativos sobre o fundo vermelho."""
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(Qt.BrushStyle.NoBrush)

        # Círculo grande direito
        pen = QPen(QColor(255, 255, 255, 18))
        pen.setWidth(0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(255, 255, 255, 18))
        p.drawEllipse(self.width() - 100, -80, 240, 240)

        # Círculo menor
        p.setBrush(QColor(255, 255, 255, 13))
        p.drawEllipse(self.width() - 20, self.height() - 20, 180, 180)

        # Anel fino
        p.setBrush(Qt.BrushStyle.NoBrush)
        pen2 = QPen(QColor(255, 255, 255, 20))
        pen2.setWidth(2)
        p.setPen(pen2)
        p.drawEllipse(self.width() - 220, -50, 120, 120)
