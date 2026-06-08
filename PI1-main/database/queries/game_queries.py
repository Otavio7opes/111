"""Queries da partida — questões, sessões, respostas e administração."""
from database.connection import get_connection


def get_random_questions(difficulty: str, n: int = 5) -> list[dict]:
    """Sorteia n questões da dificuldade escolhida, com suas alternativas."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        '''SELECT id, type, difficulty, question_text, image_path, hint_text
           FROM questions
           WHERE difficulty = %s AND active = TRUE
           ORDER BY RAND()
           LIMIT %s''',
        (difficulty, n)
    )
    questions = cursor.fetchall()

    for q in questions:
        cursor.execute(
            'SELECT id, option_text, is_correct FROM options WHERE question_id = %s',
            (q['id'],)
        )
        q['options'] = cursor.fetchall()

    return questions


def create_session(user_id: int, difficulty: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO game_sessions (user_id, difficulty) VALUES (%s, %s)',
        (user_id, difficulty)
    )
    conn.commit()
    return cursor.lastrowid


def save_answer(
    session_id: int,
    question_id: int,
    chosen_option: int | None,
    is_correct: bool,
    time_taken: int,
    points: int,
) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO game_answers
           (session_id, question_id, chosen_option, is_correct, time_taken_sec, points_earned)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (session_id, question_id, chosen_option, is_correct, time_taken, points)
    )
    conn.commit()


def finish_session(session_id: int, score: int, correct: int, wrong: int) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''UPDATE game_sessions
           SET score = %s, correct = %s, wrong = %s, finished_at = NOW()
           WHERE id = %s''',
        (score, correct, wrong, session_id)
    )
    conn.commit()


def save_hint_used(session_id: int, question_id: int, hint_type: str) -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        'INSERT INTO hints_used (session_id, question_id, hint_type) VALUES (%s, %s, %s)',
        (session_id, question_id, hint_type)
    )
    conn.commit()


def create_question(
    type_: str,
    difficulty: str,
    question_text: str,
    image_path: str,
    hint_text: str,
    created_by: int,
    options: list[dict],
) -> int:
    """
    Cria uma questão com suas alternativas.
    options: lista de {'text': str, 'is_correct': bool}
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        '''INSERT INTO questions (type, difficulty, question_text, image_path, hint_text, created_by)
           VALUES (%s, %s, %s, %s, %s, %s)''',
        (type_, difficulty, question_text, image_path or None, hint_text or None, created_by)
    )
    qid = cursor.lastrowid
    for opt in options:
        cursor.execute(
            'INSERT INTO options (question_id, option_text, is_correct) VALUES (%s, %s, %s)',
            (qid, opt['text'], opt['is_correct'])
        )
    conn.commit()
    return qid


def delete_question(question_id: int) -> None:
    """Desativa uma questão (soft delete)."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('UPDATE questions SET active = FALSE WHERE id = %s', (question_id,))
    conn.commit()
