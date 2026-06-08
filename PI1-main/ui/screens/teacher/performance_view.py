"""Tabela de desempenho da turma, clicável por aluno, com detalhe interno."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QLabel, QTableWidget,
    QTableWidgetItem, QHeaderView, QFrame, QStackedWidget, QMessageBox,
)
from PyQt6.QtCore import Qt

from database.queries.report_queries import get_class_performance
from ui.screens.teacher.student_detail import StudentDetail


class PerformanceView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('background:transparent;')
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Internal stack: 0 = class list, 1 = student detail
        self._stack = QStackedWidget()
        self._stack.setStyleSheet('background:transparent;')
        self._stack.addWidget(self._build_list_page())   # 0
        self._detail = StudentDetail()
        self._detail.back_requested.connect(lambda: self._stack.setCurrentIndex(0))
        self._stack.addWidget(self._detail)              # 1

        root.addWidget(self._stack)

    def _build_list_page(self) -> QWidget:
        page = QWidget()
        page.setStyleSheet('background:transparent;')
        col = QVBoxLayout(page)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)

        tag = QLabel('RELATÓRIO')
        tag.setStyleSheet(
            'background:transparent;color:#C8001E;font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        title = QLabel('Desempenho da Turma')
        title.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:22px;font-weight:700;letter-spacing:-0.4px;"
        )
        desc = QLabel('Clique em um aluno para ver o histórico detalhado de partidas.')
        desc.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;')

        col.addWidget(tag)
        col.addWidget(title)
        col.addWidget(desc)
        col.addSpacing(8)

        # Table wrapper card
        wrap = QFrame()
        wrap.setStyleSheet(
            'QFrame{background:white;border-radius:14px;border:1px solid #E8E2D8;}'
        )
        wrap_lay = QVBoxLayout(wrap)
        wrap_lay.setContentsMargins(0, 0, 0, 0)

        self._table = QTableWidget()
        self._table.setStyleSheet('background:transparent;border:none;')
        self._table.setColumnCount(5)
        self._table.setHorizontalHeaderLabels(
            ['Aluno', 'Partidas', 'Acerto Médio', 'Status', 'Último Acesso']
        )
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._table.verticalHeader().setVisible(False)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setShowGrid(False)
        self._table.setAlternatingRowColors(True)
        self._table.setCursor(Qt.CursorShape.PointingHandCursor)
        self._table.cellClicked.connect(self._on_row_clicked)
        self._table.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        wrap_lay.addWidget(self._table)
        col.addWidget(wrap, 1)
        return page

    def refresh(self):
        self._stack.setCurrentIndex(0)
        try:
            data = get_class_performance()
        except Exception as e:
            QMessageBox.critical(self, 'Erro', f'Falha ao carregar dados da turma.\n{e}')
            return

        self._table.setRowCount(0)
        self._students = data   # guardado para lookup ao clicar

        for row_idx, student in enumerate(data):
            self._table.insertRow(row_idx)
            acc = int(student.get('avg_accuracy') or 0)
            games = int(student.get('games') or 0)

            last = student.get('last_game')
            if last:
                last_str = last.strftime('%d/%m/%Y') if hasattr(last, 'strftime') else str(last)[:10]
            else:
                last_str = '—'

            if acc >= 70:
                status_text, status_style = 'Ótimo',    'background:#DCFCE7;color:#166534;'
            elif acc >= 50:
                status_text, status_style = 'Regular',  'background:#FEF3C7;color:#92400E;'
            else:
                status_text, status_style = 'Atenção',  'background:#FBE8EC;color:#C8001E;'

            name_item = QTableWidgetItem(student.get('full_name', ''))
            name_item.setFont(self._bold_font())
            self._table.setItem(row_idx, 0, name_item)
            self._table.setItem(row_idx, 1, QTableWidgetItem(str(games)))

            # Accuracy with mini bar — we use a label inside a cell widget
            acc_widget = self._make_acc_widget(acc)
            self._table.setCellWidget(row_idx, 2, acc_widget)

            status_item = QTableWidgetItem(status_text)
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self._table.setItem(row_idx, 3, status_item)

            last_item = QTableWidgetItem(last_str)
            last_item.setForeground(Qt.GlobalColor.gray)
            self._table.setItem(row_idx, 4, last_item)

            self._table.setRowHeight(row_idx, 48)

    @staticmethod
    def _make_acc_widget(acc: int) -> QWidget:
        w = QWidget()
        w.setStyleSheet('background:transparent;')
        row = QVBoxLayout(w)  # use a simple label for now
        row.setContentsMargins(8, 0, 8, 0)
        row.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        color = '#166534' if acc >= 70 else ('#92400E' if acc >= 50 else '#C8001E')
        lbl = QLabel(f'{acc}%')
        lbl.setStyleSheet(f'background:transparent;color:{color};font-weight:600;font-size:13px;')
        row.addWidget(lbl)
        return w

    @staticmethod
    def _bold_font():
        from PyQt6.QtGui import QFont
        f = QFont()
        f.setBold(True)
        return f

    def _on_row_clicked(self, row: int, _col: int):
        if not hasattr(self, '_students') or row >= len(self._students):
            return
        s = self._students[row]
        last = s.get('last_game')
        last_str = last.strftime('%d/%m/%Y') if (last and hasattr(last, 'strftime')) else '—'
        self._detail.load_student(
            student_id=s['id'],
            full_name=s.get('full_name', ''),
            games=int(s.get('games') or 0),
            last_game=last_str,
        )
        self._stack.setCurrentIndex(1)
