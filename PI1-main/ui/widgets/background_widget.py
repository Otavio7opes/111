"""
Widget base que pinta anéis geométricos e grid no fundo da aplicação.
Todos os widgets de tela herdam deste ou são colocados sobre ele.
"""
from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen, QColor
from PyQt6.QtCore import Qt


class BackgroundWidget(QWidget):
    """
    Widget transparente-de-conteúdo que pinta o fundo cream com
    anéis circulares e grid suave em vermelho baixa opacidade.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAutoFillBackground(False)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # 1. Fundo cream
        painter.fillRect(self.rect(), QColor('#FDFAF6'))

        w, h = self.width(), self.height()

        # 2. Grid suave (48px, vermelho 2% opacidade)
        pen_grid = QPen(QColor(200, 0, 30, 5))
        pen_grid.setWidth(1)
        painter.setPen(pen_grid)
        for x in range(0, w, 48):
            painter.drawLine(x, 0, x, h)
        for y in range(0, h, 48):
            painter.drawLine(0, y, w, y)

        painter.setBrush(Qt.BrushStyle.NoBrush)

        # 3. Anel grande — topo direito (borda 60px, ~4.5% opacidade)
        pen1 = QPen(QColor(200, 0, 30, 11))
        pen1.setWidth(60)
        painter.setPen(pen1)
        painter.drawEllipse(w - 380, -220, 560, 560)

        # 4. Anel médio — inferior esquerdo (borda 50px, ~3.5% opacidade)
        pen2 = QPen(QColor(200, 0, 30, 9))
        pen2.setWidth(50)
        painter.setPen(pen2)
        painter.drawEllipse(-140, h - 260, 420, 420)

        # 5. Anel fino menor — topo direito (decorativo)
        pen3 = QPen(QColor(200, 0, 30, 15))
        pen3.setWidth(2)
        painter.setPen(pen3)
        painter.drawEllipse(w - 130, 60, 160, 160)

        # 6. Anel fino menor — inferior esquerdo
        pen4 = QPen(QColor(200, 0, 30, 13))
        pen4.setWidth(2)
        painter.setPen(pen4)
        painter.drawEllipse(30, h - 200, 90, 90)
