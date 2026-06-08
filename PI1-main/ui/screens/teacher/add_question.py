"""Formulário para adicionar nova questão ao banco."""
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QLineEdit, QComboBox,
    QTextEdit, QScrollArea, QMessageBox,
)
from PyQt6.QtCore import Qt

import logic.auth as auth
from database.queries.game_queries import create_question

_TYPES = {
    'Identificação (imagem → nome)': 'identificacao',
    'Função (material → função)':    'funcao',
    'Associação (função → material)': 'associacao',
    'Sistema Experimental':           'sistema',
}
_DIFFS = {'Fácil': 'facil', 'Médio': 'medio', 'Difícil': 'dificil'}


class AddQuestion(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet('background:transparent;')
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet('background:transparent;')

        inner = QWidget()
        inner.setStyleSheet('background:transparent;')
        col = QVBoxLayout(inner)
        col.setContentsMargins(0, 0, 0, 24)
        col.setSpacing(8)

        tag = QLabel('GESTÃO')
        tag.setStyleSheet(
            'background:transparent;color:#C8001E;font-size:10px;font-weight:700;letter-spacing:0.5px;'
        )
        title = QLabel('Nova Questão')
        title.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:22px;font-weight:700;letter-spacing:-0.4px;"
        )
        desc = QLabel('Preencha os campos para adicionar uma questão ao banco de dados.')
        desc.setStyleSheet('background:transparent;color:#A8A29E;font-size:11px;')

        col.addWidget(tag)
        col.addWidget(title)
        col.addWidget(desc)
        col.addSpacing(12)

        # Form card
        card = QFrame()
        card.setStyleSheet('QFrame{background:white;border-radius:14px;border:1px solid #E8E2D8;}')
        form = QVBoxLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(12)

        # Type + Difficulty row
        td_row = QHBoxLayout()
        td_row.setSpacing(12)
        td_row.addLayout(self._field_col('TIPO', self._make_type_combo()))
        td_row.addLayout(self._field_col('NÍVEL', self._make_diff_combo()))
        form.addLayout(td_row)

        # Question text
        self._q_text = QTextEdit()
        self._q_text.setPlaceholderText('Ex: Qual é o nome deste material?')
        self._q_text.setFixedHeight(70)
        form.addLayout(self._field_col('ENUNCIADO', self._q_text))

        # Options A–D (A is correct)
        self._opt_fields: list[QLineEdit] = []
        opt_labels = [
            ('ALTERNATIVA A — Correta', 'Ex: Bureta'),
            ('ALTERNATIVA B',           'Ex: Proveta'),
            ('ALTERNATIVA C',           'Ex: Pipeta'),
            ('ALTERNATIVA D',           'Ex: Erlenmeyer'),
        ]
        row1 = QHBoxLayout(); row1.setSpacing(12)
        row2 = QHBoxLayout(); row2.setSpacing(12)
        for i, (lbl, ph) in enumerate(opt_labels):
            f = QLineEdit(); f.setPlaceholderText(ph); f.setMinimumHeight(36)
            self._opt_fields.append(f)
            (row1 if i < 2 else row2).addLayout(self._field_col(lbl, f))
        form.addLayout(row1)
        form.addLayout(row2)

        # Hint
        self._hint_field = QLineEdit()
        self._hint_field.setPlaceholderText('Ex: Material para medir volumes precisos')
        self._hint_field.setMinimumHeight(36)
        form.addLayout(self._field_col('DICA (opcional)', self._hint_field))

        # Image path
        self._img_field = QLineEdit()
        self._img_field.setPlaceholderText('Ex: bequer.png')
        self._img_field.setMinimumHeight(36)
        form.addLayout(self._field_col('IMAGEM (nome do arquivo em assets/images/lab/)', self._img_field))

        # Save button
        save_btn = QPushButton('Salvar questão  →')
        save_btn.setObjectName('btnRed')
        save_btn.setMinimumHeight(42)
        save_btn.setFixedWidth(200)
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.clicked.connect(self._save)
        form.addWidget(save_btn)

        col.addWidget(card)
        col.addStretch()
        scroll.setWidget(inner)
        root.addWidget(scroll)

    @staticmethod
    def _field_col(label_text: str, widget: QWidget) -> QVBoxLayout:
        col = QVBoxLayout()
        col.setSpacing(4)
        lbl = QLabel(label_text)
        lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:10px;font-weight:700;letter-spacing:0.4px;'
        )
        col.addWidget(lbl)
        col.addWidget(widget)
        return col

    def _make_type_combo(self) -> QComboBox:
        self._type_combo = QComboBox()
        self._type_combo.setMinimumHeight(36)
        for label in _TYPES:
            self._type_combo.addItem(label)
        return self._type_combo

    def _make_diff_combo(self) -> QComboBox:
        self._diff_combo = QComboBox()
        self._diff_combo.setMinimumHeight(36)
        for label in _DIFFS:
            self._diff_combo.addItem(label)
        return self._diff_combo

    def _save(self):
        q_text = self._q_text.toPlainText().strip()
        opts = [f.text().strip() for f in self._opt_fields]

        if not q_text:
            QMessageBox.warning(self, 'Atenção', 'O enunciado não pode estar vazio.')
            return
        if not opts[0]:
            QMessageBox.warning(self, 'Atenção', 'A alternativa correta (A) não pode estar vazia.')
            return
        if sum(1 for o in opts if o) < 2:
            QMessageBox.warning(self, 'Atenção', 'Preencha pelo menos duas alternativas (A e B).')
            return

        type_key  = _TYPES[self._type_combo.currentText()]
        diff_key  = _DIFFS[self._diff_combo.currentText()]
        hint_text = self._hint_field.text().strip()
        img_path  = self._img_field.text().strip()

        options = [
            {'text': o, 'is_correct': (i == 0)}
            for i, o in enumerate(opts)
            if o
        ]

        user = auth.get_current_user()
        created_by = user['id'] if user else 1

        try:
            qid = create_question(
                type_=type_key,
                difficulty=diff_key,
                question_text=q_text,
                image_path=img_path,
                hint_text=hint_text,
                created_by=created_by,
                options=options,
            )
            QMessageBox.information(self, 'Sucesso', f'Questão #{qid} salva com sucesso!')
            self._clear_form()
        except Exception as e:
            QMessageBox.critical(self, 'Erro ao salvar', str(e))

    def _clear_form(self):
        self._q_text.clear()
        for f in self._opt_fields:
            f.clear()
        self._hint_field.clear()
        self._img_field.clear()
        self._type_combo.setCurrentIndex(0)
        self._diff_combo.setCurrentIndex(0)
