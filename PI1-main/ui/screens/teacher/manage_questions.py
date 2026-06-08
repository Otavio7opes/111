"""Gerenciamento de questões com % de acerto da turma."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QPushButton,
    QHBoxLayout, QMessageBox,
)
from PyQt6.QtCore import Qt

from database.queries.report_queries import get_questions_with_accuracy
from database.queries.game_queries import delete_question

_TYPE_COLOR = {
    'identificacao': ('#1D4ED8', '#EFF6FF'),
    'funcao':        ('#5B21B6', '#F5F3FF'),
    'associacao':    ('#92400E', '#FEF3C7'),
    'sistema':       ('#C8001E', '#FBE8EC'),
}
_TYPE_LABEL = {
    'identificacao': 'Identificação',
    'funcao':        'Função',
    'associacao':    'Associação',
    'sistema':       'Sistema',
}
_DIFF_LABEL = {'facil': 'Fácil', 'medio': 'Médio', 'dificil': 'Difícil'}
_DIFF_COLOR = {
    'facil':   ('#166534', '#DCFCE7'),
    'medio':   ('#92400E', '#FEF3C7'),
    'dificil': ('#C8001E', '#FBE8EC'),
}


class ManageQuestions(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('background:transparent;')
        self._rows: list[dict] = []
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)

        tag = QLabel('GESTÃO')
        tag.setStyleSheet(
            'background:transparent;color:#C8001E;font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        title = QLabel('Gerenciar Questões')
        title.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:22px;font-weight:700;letter-spacing:-0.4px;"
        )
        desc = QLabel(
            '% Acerto mostra o desempenho da turma. '
            'Questões em vermelho podem precisar de revisão ou dica melhor.'
        )
        desc.setWordWrap(True)
        desc.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;')

        root.addWidget(tag)
        root.addWidget(title)
        root.addWidget(desc)
        root.addSpacing(4)

        wrap = QFrame()
        wrap.setStyleSheet('QFrame{background:white;border-radius:14px;border:1px solid #E8E2D8;}')
        wrap_lay = QVBoxLayout(wrap)
        wrap_lay.setContentsMargins(0, 0, 0, 0)

        self._table = QTableWidget()
        self._table.setStyleSheet('background:transparent;border:none;')
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(
            ['ID', 'Tipo', 'Nível', 'Enunciado', '% Acerto', 'Ações']
        )
        hh = self._table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setShowGrid(False)
        self._table.setAlternatingRowColors(True)
        self._table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        wrap_lay.addWidget(self._table)
        root.addWidget(wrap, 1)

    def refresh(self):
        try:
            self._rows = get_questions_with_accuracy()
        except Exception as e:
            QMessageBox.critical(self, 'Erro', f'Falha ao carregar questões.\n{e}')
            return

        self._table.setRowCount(0)
        for idx, q in enumerate(self._rows):
            self._table.insertRow(idx)

            # ID
            self._table.setItem(idx, 0, QTableWidgetItem(str(q['id'])))

            # Type badge
            self._table.setCellWidget(idx, 1, self._badge_widget(
                _TYPE_LABEL.get(q['type'], q['type']),
                *_TYPE_COLOR.get(q['type'], ('#1C1917', '#F5F1EB'))
            ))

            # Difficulty badge
            self._table.setCellWidget(idx, 2, self._badge_widget(
                _DIFF_LABEL.get(q['difficulty'], q['difficulty']),
                *_DIFF_COLOR.get(q['difficulty'], ('#1C1917', '#F5F1EB'))
            ))

            # Question text (truncated)
            text = q.get('question_text', '')
            text_item = QTableWidgetItem(text[:60] + '…' if len(text) > 60 else text)
            text_item.setToolTip(text)
            self._table.setItem(idx, 3, text_item)

            # Accuracy
            acc = q.get('accuracy')
            if acc is None:
                acc_widget = self._acc_widget(None)
            else:
                acc_widget = self._acc_widget(int(acc))
            self._table.setCellWidget(idx, 4, acc_widget)

            # Delete button
            del_btn = QPushButton('Excluir')
            del_btn.setStyleSheet(
                'QPushButton{background:none;border:none;color:#C8001E;font-size:11px;font-weight:600;}'
                'QPushButton:hover{text-decoration:underline;}'
            )
            del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            del_btn.clicked.connect(lambda _, qid=q['id'], row=idx: self._delete(qid, row))
            self._table.setCellWidget(idx, 5, del_btn)
            self._table.setRowHeight(idx, 46)

    @staticmethod
    def _badge_widget(text: str, fg: str, bg: str) -> QWidget:
        w = QWidget()
        w.setStyleSheet('background:transparent;')
        lay = QHBoxLayout(w)
        lay.setContentsMargins(6, 0, 6, 0)
        lay.setAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        lbl = QLabel(text)
        lbl.setStyleSheet(
            f'background:{bg};color:{fg};border-radius:99px;'
            f'padding:2px 8px;font-size:10px;font-weight:700;'
        )
        lay.addWidget(lbl)
        return w

    @staticmethod
    def _acc_widget(acc: int | None) -> QWidget:
        w = QWidget()
        w.setStyleSheet('background:transparent;')
        lay = QHBoxLayout(w)
        lay.setContentsMargins(8, 0, 8, 0)
        lay.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        if acc is None:
            lbl = QLabel('—')
            lbl.setStyleSheet('background:transparent;color:#A8A29E;font-size:12px;')
        else:
            color = '#166534' if acc >= 70 else ('#92400E' if acc >= 50 else '#C8001E')
            prefix = '⚠ ' if acc < 50 else ''
            lbl = QLabel(f'{prefix}{acc}%')
            lbl.setStyleSheet(
                f'background:transparent;color:{color};font-size:12px;font-weight:600;'
            )
        lay.addWidget(lbl)
        return w

    def _delete(self, question_id: int, row: int):
        reply = QMessageBox.question(
            self, 'Confirmar exclusão',
            f'Deseja desativar a questão #{question_id}?\nEla não aparecerá mais nas partidas.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply != QMessageBox.StandardButton.Yes:
            return
        try:
            delete_question(question_id)
            self._table.removeRow(row)
        except Exception as e:
            QMessageBox.critical(self, 'Erro', str(e))
