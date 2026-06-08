"""Histórico detalhado de partidas de um aluno."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QScrollArea,
)
from PyQt6.QtCore import Qt, pyqtSignal

from database.queries.report_queries import get_student_history, get_student_stats

_DIFF_LABEL = {'facil': 'Fácil', 'medio': 'Médio', 'dificil': 'Difícil'}
_DIFF_COLOR = {
    'facil':   ('#166534', '#DCFCE7'),
    'medio':   ('#92400E', '#FEF3C7'),
    'dificil': ('#C8001E', '#FBE8EC'),
}


class StudentDetail(QWidget):
    back_requested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('background:transparent;')
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(12)

        # Back button
        back_btn = QPushButton('← Voltar para a turma')
        back_btn.setStyleSheet(
            'QPushButton{background:none;border:none;color:#C8001E;'
            'font-size:12px;font-weight:600;padding:0;}'
            'QPushButton:hover{color:#9A0016;}'
        )
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.setFixedHeight(24)
        back_btn.clicked.connect(self.back_requested.emit)
        root.addWidget(back_btn, alignment=Qt.AlignmentFlag.AlignLeft)

        # Student summary card
        self._summary_card = QFrame()
        self._summary_card.setStyleSheet(
            'QFrame{background:white;border-radius:14px;border:1px solid #E8E2D8;}'
        )
        sc_row = QHBoxLayout(self._summary_card)
        sc_row.setContentsMargins(18, 14, 18, 14)
        sc_row.setSpacing(14)

        self._avatar = QLabel('AB')
        self._avatar.setFixedSize(44, 44)
        self._avatar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._avatar.setStyleSheet(
            "background:#243438;color:white;border-radius:12px;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:15px;font-weight:700;"
        )

        info_col = QVBoxLayout()
        info_col.setSpacing(2)
        self._name_lbl = QLabel('—')
        self._name_lbl.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:16px;font-weight:700;"
        )
        self._sub_lbl = QLabel('—')
        self._sub_lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:11px;'
        )
        info_col.addWidget(self._name_lbl)
        info_col.addWidget(self._sub_lbl)

        # Mini metrics grid
        self._metrics_row = QHBoxLayout()
        self._metrics_row.setSpacing(8)

        sc_row.addWidget(self._avatar)
        sc_row.addLayout(info_col, 1)
        sc_row.addLayout(self._metrics_row)
        root.addWidget(self._summary_card)

        # History list
        hist_lbl = QLabel('HISTÓRICO DE PARTIDAS')
        hist_lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        root.addWidget(hist_lbl)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet('background:transparent;')
        self._hist_content = QWidget()
        self._hist_content.setStyleSheet('background:transparent;')
        self._hist_layout = QVBoxLayout(self._hist_content)
        self._hist_layout.setContentsMargins(0, 0, 0, 0)
        self._hist_layout.setSpacing(6)
        self._hist_layout.addStretch()
        scroll.setWidget(self._hist_content)
        root.addWidget(scroll, 1)

    def load_student(self, student_id: int, full_name: str, games: int, last_game: str):
        initials = ''.join(w[0].upper() for w in full_name.split()[:2])
        self._avatar.setText(initials)
        self._name_lbl.setText(full_name)
        self._sub_lbl.setText(f'{games} partidas  ·  Último acesso: {last_game}')

        try:
            stats = get_student_stats(student_id)
            acc   = int(stats.get('avg_accuracy') or 0)
            total_score = int(stats.get('total_score') or 0)
        except Exception:
            acc, total_score = 0, 0

        # Rebuild metrics
        while self._metrics_row.count():
            item = self._metrics_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        for val, lbl_text in [
            (f'{acc}%',   'Acerto'),
            (str(games),  'Partidas'),
            (str(total_score), 'Pts Total'),
        ]:
            cell = QFrame()
            cell.setStyleSheet(
                'QFrame{background:#F5F1EB;border-radius:10px;border:none;}'
            )
            cell.setFixedSize(80, 52)
            cl = QVBoxLayout(cell)
            cl.setContentsMargins(0, 0, 0, 0)
            cl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vl = QLabel(val)
            vl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            vl.setStyleSheet(
                "background:transparent;color:#C8001E;"
                "font-family:'Playfair Display','Georgia',serif;"
                "font-size:16px;font-weight:700;"
            )
            ll = QLabel(lbl_text.upper())
            ll.setAlignment(Qt.AlignmentFlag.AlignCenter)
            ll.setStyleSheet(
                'background:transparent;color:#A8A29E;font-size:9px;font-weight:700;'
            )
            cl.addWidget(vl)
            cl.addWidget(ll)
            self._metrics_row.addWidget(cell)

        # Load history
        self._load_history(student_id)

    def _load_history(self, user_id: int):
        # Clear existing rows (except stretch at end)
        while self._hist_layout.count() > 1:
            item = self._hist_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        try:
            rows = get_student_history(user_id)
        except Exception:
            rows = []

        for row in rows:
            diff = row.get('difficulty', 'facil')
            fg, bg = _DIFF_COLOR.get(diff, ('#1C1917', '#F5F1EB'))
            diff_label = _DIFF_LABEL.get(diff, diff)
            score   = row.get('score', 0)
            correct = row.get('correct', 0)
            total_q = row.get('total_q', 5)
            pct     = round((correct / total_q) * 100) if total_q > 0 else 0

            finished = row.get('finished_at')
            if finished:
                date_str = finished.strftime('%d/%m/%Y') if hasattr(finished, 'strftime') else str(finished)[:10]
            else:
                date_str = '—'

            pct_color = '#166534' if pct >= 70 else ('#92400E' if pct >= 50 else '#C8001E')

            frame = QFrame()
            frame.setStyleSheet(
                'QFrame{background:white;border-radius:12px;border:1px solid #E8E2D8;}'
            )
            row_lay = QHBoxLayout(frame)
            row_lay.setContentsMargins(14, 10, 14, 10)
            row_lay.setSpacing(12)

            date_lbl = QLabel(date_str)
            date_lbl.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;min-width:78px;')

            diff_badge = QLabel(diff_label)
            diff_badge.setStyleSheet(
                f'background:{bg};color:{fg};border-radius:99px;'
                f'padding:2px 10px;font-size:10px;font-weight:700;'
            )

            score_lbl = QLabel(f'★ {score}')
            score_lbl.setStyleSheet(
                "background:transparent;color:#C8001E;"
                "font-family:'Playfair Display','Georgia',serif;"
                "font-size:14px;font-weight:700;min-width:60px;"
            )

            correct_lbl = QLabel(f'{correct}/{total_q} certas')
            correct_lbl.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;')

            pct_lbl = QLabel(f'{pct}%')
            pct_lbl.setStyleSheet(
                f'background:transparent;color:{pct_color};font-size:13px;font-weight:700;'
            )

            row_lay.addWidget(date_lbl)
            row_lay.addWidget(diff_badge)
            row_lay.addWidget(score_lbl)
            row_lay.addWidget(correct_lbl)
            row_lay.addStretch()
            row_lay.addWidget(pct_lbl)

            self._hist_layout.insertWidget(self._hist_layout.count() - 1, frame)
