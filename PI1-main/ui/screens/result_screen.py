"""Tela de resultado da partida com pontuação e estatísticas."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGraphicsDropShadowEffect,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QPainter


_LABELS = {'facil': 'Fácil', 'medio': 'Médio', 'dificil': 'Difícil'}


class ResultScreen(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setAutoFillBackground(False)
        self._setup_ui()

    # ------------------------------------------------------------------ #
    #  UI                                                                  #
    # ------------------------------------------------------------------ #
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._build_topbar())
        root.addWidget(self._build_body(), 1)

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet(
            'QFrame { background:rgba(253,250,246,230);'
            ' border-bottom:1px solid #E8E2D8; border-radius:0; }'
        )
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 0, 24, 0)

        brand_mark = QFrame()
        brand_mark.setFixedSize(34, 34)
        brand_mark.setStyleSheet('QFrame{background:#C8001E;border-radius:9px;border:none;}')
        bm = QLabel('⚗')
        bm.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bm.setStyleSheet('color:white;font-size:16px;background:transparent;')
        QVBoxLayout(brand_mark).addWidget(bm)

        wordmark = QLabel()
        wordmark.setText('<span style="color:#1C1917;font-weight:700;">Lab</span>'
                         '<span style="color:#C8001E;font-style:italic;font-weight:700;">Quiz</span>')
        wordmark.setTextFormat(Qt.TextFormat.RichText)
        wordmark.setStyleSheet(
            "background:transparent;"
            "font-family:'Playfair Display','Georgia',serif;font-size:15px;"
        )

        row.addWidget(brand_mark)
        row.addSpacing(10)
        row.addWidget(wordmark)
        row.addStretch()
        return bar

    def _build_body(self) -> QWidget:
        wrap = QWidget()
        wrap.setStyleSheet('background:transparent;')
        outer = QVBoxLayout(wrap)
        outer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        outer.setContentsMargins(24, 24, 24, 24)

        card = QFrame()
        card.setFixedWidth(460)
        card.setStyleSheet('QFrame{background:white;border-radius:20px;border:1px solid #E8E2D8;}')
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(32)
        shadow.setOffset(0, 8)
        shadow.setColor(QColor(28, 25, 23, 26))
        card.setGraphicsEffect(shadow)

        col = QVBoxLayout(card)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)

        # Red header
        self._header = _RedHeader()
        col.addWidget(self._header)

        # Score block
        score_block = QFrame()
        score_block.setStyleSheet(
            'QFrame{background:transparent;border:none;'
            'border-bottom:1px solid #F5F1EB;}'
        )
        sb = QVBoxLayout(score_block)
        sb.setContentsMargins(24, 18, 24, 18)
        sb.setSpacing(4)
        self._score_lbl = QLabel('0')
        self._score_lbl.setStyleSheet(
            "background:transparent;color:#C8001E;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:52px;font-weight:900;letter-spacing:-2px;"
        )
        pts_sub = QLabel('PONTOS NESTA PARTIDA')
        pts_sub.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        sb.addWidget(self._score_lbl)
        sb.addWidget(pts_sub)
        col.addWidget(score_block)

        # Stats band
        band = QFrame()
        band.setStyleSheet(
            'QFrame{background:transparent;border:none;border-bottom:1px solid #F5F1EB;}'
        )
        band_row = QHBoxLayout(band)
        band_row.setContentsMargins(0, 0, 0, 0)
        band_row.setSpacing(0)

        self._correct_lbl = self._band_cell('0', 'CERTAS',   '#166534', True)
        self._wrong_lbl   = self._band_cell('0', 'ERRADAS',  '#C8001E', True)
        self._time_lbl    = self._band_cell('—', 'T. MÉDIO', '#1C1917', False)
        band_row.addWidget(self._correct_lbl[0])
        band_row.addWidget(self._wrong_lbl[0])
        band_row.addWidget(self._time_lbl[0])
        col.addWidget(band)

        # Action buttons
        actions = QFrame()
        actions.setStyleSheet('QFrame{background:transparent;border:none;}')
        act_row = QHBoxLayout(actions)
        act_row.setContentsMargins(20, 16, 20, 20)
        act_row.setSpacing(10)

        btn_menu = QPushButton('← Menu')
        btn_menu.setObjectName('btnGhost')
        btn_menu.setMinimumHeight(40)
        btn_menu.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_menu.clicked.connect(self.main_window.show_home)

        self._replay_btn = QPushButton('Jogar novamente  →')
        self._replay_btn.setObjectName('btnRed')
        self._replay_btn.setMinimumHeight(40)
        self._replay_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self._replay_btn.clicked.connect(self.main_window.replay_game)

        act_row.addWidget(btn_menu)
        act_row.addWidget(self._replay_btn, 1)
        col.addWidget(actions)

        outer.addWidget(card)
        return wrap

    @staticmethod
    def _band_cell(value: str, label: str, color: str, border_right: bool):
        cell = QFrame()
        border = 'border-right:1px solid #F5F1EB;' if border_right else ''
        cell.setStyleSheet(f'QFrame{{background:transparent;border:none;{border}}}')
        col = QVBoxLayout(cell)
        col.setContentsMargins(0, 14, 0, 14)
        col.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        val = QLabel(value)
        val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        val.setStyleSheet(
            f"background:transparent;color:{color};"
            f"font-family:'Playfair Display','Georgia',serif;"
            f"font-size:24px;font-weight:700;"
        )
        lbl = QLabel(label)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;'
            'font-size:10px;font-weight:700;letter-spacing:0.3px;'
        )
        col.addWidget(val)
        col.addWidget(lbl)
        return cell, val

    # ------------------------------------------------------------------ #
    #  Data                                                                #
    # ------------------------------------------------------------------ #
    def show_result(self, result: dict):
        score   = result.get('score', 0)
        correct = result.get('correct', 0)
        wrong   = result.get('wrong', 0)
        diff    = result.get('difficulty', 'facil')
        total   = correct + wrong

        pct = round((correct / total) * 100) if total > 0 else 0
        if pct >= 80:
            title = 'Excelente!'
        elif pct >= 60:
            title = 'Muito bom!'
        elif pct >= 40:
            title = 'Bom esforço!'
        else:
            title = 'Continue praticando!'

        self._header.set_text(title, f'Partida concluída — Nível {_LABELS.get(diff, diff)}')
        self._score_lbl.setText(str(score))
        self._correct_lbl[1].setText(str(correct))
        self._wrong_lbl[1].setText(str(wrong))


class _RedHeader(QFrame):
    """Cabeçalho vermelho do card de resultado."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('QFrame{background:#C8001E;border-radius:0;border:none;}')
        self.setMinimumHeight(110)

        col = QVBoxLayout(self)
        col.setContentsMargins(24, 22, 24, 18)
        col.setSpacing(4)

        self._lbl = QLabel('RESULTADO DA PARTIDA')
        self._lbl.setStyleSheet(
            'background:transparent;color:rgba(255,255,255,153);'
            'font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        self._title = QLabel('Excelente!')
        self._title.setStyleSheet(
            "background:transparent;color:white;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:34px;font-weight:900;letter-spacing:-1px;"
        )
        self._sub = QLabel('Partida concluída')
        self._sub.setStyleSheet(
            'background:transparent;color:rgba(255,255,255,158);font-size:11px;'
        )
        col.addWidget(self._lbl)
        col.addWidget(self._title)
        col.addWidget(self._sub)

    def set_text(self, title: str, sub: str):
        self._title.setText(title)
        self._sub.setText(sub)

    def paintEvent(self, event):
        super().paintEvent(event)
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setBrush(QColor(255, 255, 255, 20))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawEllipse(self.width() - 80, -60, 200, 200)
        p.setBrush(QColor(255, 255, 255, 13))
        p.drawEllipse(-30, self.height() - 40, 140, 140)
