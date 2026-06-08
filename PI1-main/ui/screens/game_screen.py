"""Tela do jogo: imagem do material, timer, alternativas e ajudas."""
import os
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QFrame, QGridLayout, QSizePolicy,
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QPixmap, QColor, QPainter

import logic.game as game
from ui.widgets.option_button import OptionButton
from ui.widgets.toast_notification import ToastNotification
from ui.styles.theme import TIME_LIMITS

_TYPE_LABELS = {
    'identificacao': 'Identificação',
    'funcao':        'Função',
    'associacao':    'Associação',
    'sistema':       'Sistema',
}
_DIFF_LABELS = {'facil': 'Fácil', 'medio': 'Médio', 'dificil': 'Difícil'}

_PILL_NORMAL = (
    'background:#F5F1EB;color:#44403C;border-radius:99px;'
    'padding:3px 14px;font-size:12px;font-weight:600;'
)
_PILL_WARN = (
    'background:#FEF3C7;color:#92400E;border-radius:99px;'
    'padding:3px 14px;font-size:12px;font-weight:600;'
)
_PILL_DANGER = (
    'background:#FBE8EC;color:#C8001E;border-radius:99px;'
    'padding:3px 14px;font-size:12px;font-weight:600;'
)
_HELP_BTN = (
    'QPushButton{background:white;border:1.5px solid #E8E2D8;border-radius:99px;'
    'padding:4px 14px;font-size:12px;font-weight:500;color:#44403C;}'
    'QPushButton:hover:!disabled{border-color:#243438;color:#243438;}'
    'QPushButton:disabled{opacity:0.4;color:#A8A29E;border-color:#E8E2D8;}'
)


class GameScreen(QWidget):
    def __init__(self, main_window):
        super().__init__(main_window)
        self.main_window = main_window
        self.setAutoFillBackground(False)

        self._question: dict = {}
        self._difficulty: str = 'facil'
        self._q_index: int = 0
        self._answered: bool = False
        self._used_hint: bool = False
        self._used_eliminate: bool = False
        self._hints_left: int = 2
        self._elim_left: int = 2
        self._time_left: int = 20
        self._score: int = 0

        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)

        self._setup_ui()

    # ------------------------------------------------------------------ #
    #  UI build                                                            #
    # ------------------------------------------------------------------ #
    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_topbar())
        root.addWidget(self._build_gamebar())

        # Scrollable body
        from PyQt6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet('background:transparent;')

        body_wrap = QWidget()
        body_wrap.setStyleSheet('background:transparent;')
        scroll.setWidget(body_wrap)

        body = QVBoxLayout(body_wrap)
        body.setContentsMargins(32, 16, 32, 24)
        body.setSpacing(12)

        # Question meta row
        meta_row = QHBoxLayout()
        self._type_tag = QLabel('Identificação')
        self._type_tag.setStyleSheet(
            'background:#243438;color:white;border-radius:99px;'
            'padding:3px 12px;font-size:10px;font-weight:700;letter-spacing:0.3px;'
        )
        self._q_num = QLabel('1 / 5')
        self._q_num.setStyleSheet('background:transparent;color:#A8A29E;font-size:12px;')
        meta_row.addWidget(self._type_tag)
        meta_row.addStretch()
        meta_row.addWidget(self._q_num)
        body.addLayout(meta_row)

        # Question card
        self._q_card = QFrame()
        self._q_card.setStyleSheet(
            'QFrame{background:white;border-radius:20px;border:1px solid #E8E2D8;}'
        )
        q_card_layout = QVBoxLayout(self._q_card)
        q_card_layout.setContentsMargins(0, 0, 0, 0)
        q_card_layout.setSpacing(0)

        top_part = QFrame()
        top_part.setStyleSheet(
            'QFrame{background:transparent;border:none;'
            'border-bottom:1px solid #F5F1EB;}'
        )
        top_lay = QVBoxLayout(top_part)
        top_lay.setContentsMargins(22, 18, 22, 18)
        self._q_text = QLabel()
        self._q_text.setWordWrap(True)
        self._q_text.setStyleSheet(
            "background:transparent;color:#1C1917;"
            "font-family:'Playfair Display','Georgia',serif;"
            "font-size:18px;font-weight:600;letter-spacing:-0.2px;line-height:1.4;"
        )
        top_lay.addWidget(self._q_text)
        q_card_layout.addWidget(top_part)

        # Image area
        img_area = QFrame()
        img_area.setMinimumHeight(155)
        img_area.setStyleSheet('QFrame{background:#FDFAF6;border:none;}')
        img_lay = QVBoxLayout(img_area)
        img_lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._img_label = QLabel()
        self._img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._img_label.setFixedHeight(140)
        self._img_label.setStyleSheet('background:transparent;color:#A8A29E;font-size:12px;')
        img_lay.addWidget(self._img_label)
        q_card_layout.addWidget(img_area)

        body.addWidget(self._q_card)

        # Options grid 2×2
        self._option_btns: list[OptionButton] = []
        grid = QGridLayout()
        grid.setSpacing(8)
        for i in range(4):
            btn = OptionButton(chr(65 + i))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _, idx=i: self._select_answer(idx))
            self._option_btns.append(btn)
            grid.addWidget(btn, i // 2, i % 2)
        body.addLayout(grid)

        # Hint box (hidden by default)
        self._hint_box = QFrame()
        self._hint_box.setStyleSheet(
            'QFrame{background:qlineargradient(x1:0,y1:0,x2:1,y2:1,'
            'stop:0 #EAF3F7,stop:1 #E2EDF2);'
            'border-left:3px solid #243438;border-radius:0 10px 10px 0;border-top:none;border-right:none;border-bottom:none;}'
        )
        hint_lay = QHBoxLayout(self._hint_box)
        hint_lay.setContentsMargins(14, 10, 14, 10)
        self._hint_text = QLabel()
        self._hint_text.setWordWrap(True)
        self._hint_text.setStyleSheet(
            'background:transparent;color:#384F55;font-size:12px;font-style:italic;line-height:1.5;'
        )
        hint_lay.addWidget(self._hint_text)
        self._hint_box.hide()
        body.addWidget(self._hint_box)

        # Help buttons bar
        helps = QHBoxLayout()
        helps.setSpacing(8)
        self._btn_elim = QPushButton()
        self._btn_elim.setStyleSheet(_HELP_BTN)
        self._btn_elim.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_elim.clicked.connect(self._do_eliminate)

        self._btn_hint = QPushButton()
        self._btn_hint.setStyleSheet(_HELP_BTN)
        self._btn_hint.setCursor(Qt.CursorShape.PointingHandCursor)
        self._btn_hint.clicked.connect(self._do_hint)

        helps.addWidget(self._btn_elim)
        helps.addWidget(self._btn_hint)
        helps.addStretch()
        body.addLayout(helps)
        body.addStretch()

        root.addWidget(scroll, 1)

        # Toast (flutuante)
        self._toast = ToastNotification(self)

    def _build_topbar(self) -> QFrame:
        bar = QFrame()
        bar.setFixedHeight(56)
        bar.setStyleSheet(
            'QFrame{background:rgba(253,250,246,230);'
            'border-bottom:1px solid #E8E2D8;border-radius:0;}'
        )
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 0, 24, 0)

        mark = QFrame()
        mark.setFixedSize(34, 34)
        mark.setStyleSheet('QFrame{background:#C8001E;border-radius:9px;border:none;}')
        ml = QLabel('⚗')
        ml.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ml.setStyleSheet('color:white;font-size:16px;background:transparent;')
        QVBoxLayout(mark).addWidget(ml)

        wm = QLabel()
        wm.setText('<span style="color:#1C1917;font-weight:700;">Lab</span>'
                   '<span style="color:#C8001E;font-style:italic;font-weight:700;">Quiz</span>')
        wm.setTextFormat(Qt.TextFormat.RichText)
        wm.setStyleSheet(
            "background:transparent;"
            "font-family:'Playfair Display','Georgia',serif;font-size:15px;"
        )

        exit_btn = QPushButton('← Sair')
        exit_btn.setObjectName('btnIcon')
        exit_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        exit_btn.clicked.connect(self._confirm_exit)

        row.addWidget(mark)
        row.addSpacing(10)
        row.addWidget(wm)
        row.addStretch()
        row.addWidget(exit_btn)
        return bar

    def _build_gamebar(self) -> QFrame:
        bar = QFrame()
        bar.setFixedHeight(48)
        bar.setStyleSheet(
            'QFrame{background:rgba(253,250,246,210);'
            'border-bottom:1px solid #E8E2D8;border-radius:0;}'
        )
        row = QHBoxLayout(bar)
        row.setContentsMargins(24, 0, 24, 0)
        row.setSpacing(14)

        # Progress
        prog_wrap = QWidget()
        prog_wrap.setFixedWidth(220)
        prog_wrap.setStyleSheet('background:transparent;')
        pw = QVBoxLayout(prog_wrap)
        pw.setContentsMargins(0, 0, 0, 0)
        pw.setSpacing(4)
        self._prog_lbl = QLabel('Questão 1 de 5')
        self._prog_lbl.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:10px;font-weight:700;letter-spacing:0.3px;'
        )
        track = QFrame()
        track.setFixedHeight(4)
        track.setStyleSheet('QFrame{background:#E8E2D8;border-radius:2px;}')
        track_lay = QHBoxLayout(track)
        track_lay.setContentsMargins(0, 0, 0, 0)
        self._prog_fill = QFrame()
        self._prog_fill.setStyleSheet('QFrame{background:#C8001E;border-radius:2px;}')
        self._prog_fill.setFixedHeight(4)
        track_lay.addWidget(self._prog_fill)
        track_lay.addStretch()
        pw.addWidget(self._prog_lbl)
        pw.addWidget(track)

        # Timer pill
        self._timer_pill = QLabel('20s')
        self._timer_pill.setStyleSheet(_PILL_NORMAL)

        # Score pill
        self._score_pill = QLabel('★  0 pts')
        self._score_pill.setStyleSheet(
            'background:#FBE8EC;color:#C8001E;border-radius:99px;'
            'padding:3px 14px;font-size:12px;font-weight:600;'
        )

        # Level tag
        self._level_tag = QLabel('Nível: Fácil')
        self._level_tag.setStyleSheet(
            'background:transparent;color:#A8A29E;font-size:11px;margin-left:auto;'
        )

        row.addWidget(prog_wrap)
        row.addWidget(self._timer_pill)
        row.addWidget(self._score_pill)
        row.addStretch()
        row.addWidget(self._level_tag)
        return bar

    # ------------------------------------------------------------------ #
    #  Public API (called by MainWindow)                                   #
    # ------------------------------------------------------------------ #
    def start_game(self, difficulty: str, questions: list[dict]):
        """Inicializa o estado e carrega a primeira questão."""
        self._difficulty = difficulty
        self._questions = questions
        self._score = 0
        self._hints_left = 2
        self._elim_left = 2
        self._level_tag.setText(f'Nível: {_DIFF_LABELS.get(difficulty, difficulty)}')
        self._update_score_pill()
        self._update_help_buttons()
        self.load_question(questions[0], 0)

    def load_question(self, question: dict, index: int):
        """Carrega uma questão na tela e reinicia o timer."""
        self._timer.stop()
        self._question = question
        self._q_index = index
        self._answered = False
        self._used_hint = False
        self._used_eliminate = False

        # Progress
        total = len(self._questions) if hasattr(self, '_questions') else 5
        self._prog_lbl.setText(f'Questão {index + 1} de {total}')
        fill_pct = (index + 1) / total
        self._prog_fill.setFixedWidth(max(4, int(220 * fill_pct)))
        self._q_num.setText(f'{index + 1} / {total}')

        # Type tag
        self._type_tag.setText(_TYPE_LABELS.get(question.get('type', ''), 'Questão'))

        # Question text
        self._q_text.setText(question.get('question_text', ''))

        # Image
        self._load_image(question.get('image_path', ''))

        # Hint
        self._hint_box.hide()
        self._hint_text.setText(f"Dica: {question.get('hint_text', '')}")

        # Options
        options = question.get('options', [])
        for i, btn in enumerate(self._option_btns):
            btn.reset()
            btn.setEnabled(True)
            if i < len(options):
                btn.setText(options[i].get('option_text', ''))
                btn.setVisible(True)
            else:
                btn.setVisible(False)

        self._update_help_buttons()

        # Timer
        self._time_left = TIME_LIMITS.get(self._difficulty, 20)
        self._update_timer_pill()
        self._timer.start()

    def _load_image(self, image_path: str):
        """Carrega imagem do material; mostra placeholder se não encontrada."""
        if image_path:
            full = os.path.join('assets', 'images', 'lab', image_path)
            px = QPixmap(full)
            if not px.isNull():
                self._img_label.setPixmap(
                    px.scaled(140, 140,
                              Qt.AspectRatioMode.KeepAspectRatio,
                              Qt.TransformationMode.SmoothTransformation)
                )
                self._img_label.setText('')
                return
        # Placeholder
        name = (image_path or '').replace('.png', '').replace('_', ' ').title()
        self._img_label.setPixmap(QPixmap())
        self._img_label.setText(f'[ {name or "Imagem não disponível"} ]')

    # ------------------------------------------------------------------ #
    #  Game logic                                                          #
    # ------------------------------------------------------------------ #
    def _select_answer(self, idx: int | None):
        if self._answered:
            return
        self._answered = True
        self._timer.stop()

        time_limit = TIME_LIMITS.get(self._difficulty, 20)
        time_taken = time_limit - self._time_left

        options = self._question.get('options', [])
        correct_idx = next(
            (i for i, o in enumerate(options) if o.get('is_correct')), None
        )

        # Mark buttons
        if correct_idx is not None:
            self._option_btns[correct_idx].mark_correct()
        if idx is not None and idx != correct_idx:
            self._option_btns[idx].mark_wrong()

        # Submit to logic layer
        chosen_id = options[idx]['id'] if (idx is not None and idx < len(options)) else None
        try:
            pts = game.submit_answer(
                question_id=self._question['id'],
                chosen_option_id=chosen_id,
                time_taken=time_taken,
                used_hint=self._used_hint,
                used_eliminate=self._used_eliminate,
            )
        except Exception:
            pts = 0

        # Feedback
        if idx is None:
            self._toast.show_message('Tempo esgotado', error=True)
        elif idx != correct_idx:
            self._toast.show_message('Incorreto', error=True)
        else:
            self._score += pts
            self._update_score_pill()
            self._toast.show_message(f'Correto!  +{pts} pts', error=False)

        # Disable all buttons
        for btn in self._option_btns:
            if btn.isEnabled():
                btn.setEnabled(False)

        # Advance after 1.5 s
        QTimer.singleShot(1500, self.main_window.next_question)

    def _tick(self):
        self._time_left -= 1
        self._update_timer_pill()
        if self._time_left <= 0:
            self._timer.stop()
            if not self._answered:
                self._select_answer(None)

    def _update_timer_pill(self):
        t = max(0, self._time_left)
        text = f'⏱  {t}s'
        if t <= 5:
            self._timer_pill.setStyleSheet(_PILL_DANGER)
        elif t <= 10:
            self._timer_pill.setStyleSheet(_PILL_WARN)
        else:
            self._timer_pill.setStyleSheet(_PILL_NORMAL)
        self._timer_pill.setText(text)

    def _update_score_pill(self):
        self._score_pill.setText(f'★  {self._score} pts')

    def _update_help_buttons(self):
        self._btn_elim.setText(f'✕  Eliminar 2  [{self._elim_left}]')
        self._btn_elim.setEnabled(self._elim_left > 0)
        self._btn_hint.setText(f'?  Ver dica  [{self._hints_left}]')
        self._btn_hint.setEnabled(self._hints_left > 0)

    def _do_eliminate(self):
        if self._answered or self._elim_left <= 0:
            return
        self._used_eliminate = True
        self._elim_left -= 1
        self._update_help_buttons()

        options = self._question.get('options', [])
        correct_idx = next(
            (i for i, o in enumerate(options) if o.get('is_correct')), None
        )
        eliminated = 0
        for i, btn in enumerate(self._option_btns):
            if eliminated >= 2:
                break
            if i != correct_idx and btn.isEnabled():
                btn.mark_eliminated()
                eliminated += 1

        try:
            game.record_hint(self._question['id'], 'eliminate')
        except Exception:
            pass

    def _do_hint(self):
        if self._answered or self._hints_left <= 0:
            return
        self._used_hint = True
        self._hints_left -= 1
        self._update_help_buttons()
        self._hint_box.show()

        try:
            game.record_hint(self._question['id'], 'dica')
        except Exception:
            pass

    def _confirm_exit(self):
        from PyQt6.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self, 'Sair da partida',
            'Deseja sair? O progresso desta partida será perdido.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if reply == QMessageBox.StandardButton.Yes:
            self._timer.stop()
            self.main_window.show_home()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Reposiciona o toast ao redimensionar
        if hasattr(self, '_toast') and self._toast.isVisible():
            self._toast.show_message(self._toast.text(),
                                     'C8001E' in self._toast.styleSheet())
