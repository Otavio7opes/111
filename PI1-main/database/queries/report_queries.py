"""Queries do painel do professor e estatísticas de alunos."""
from database.connection import get_connection


def get_student_stats(user_id: int) -> dict:
    """Retorna estatísticas resumidas de um aluno para exibir na hero strip."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        '''SELECT
             COUNT(id)                                                    AS games,
             COALESCE(SUM(score), 0)                                      AS total_score,
             COALESCE(ROUND(AVG(
               CASE WHEN total_q > 0 THEN correct / total_q * 100 END
             ), 0), 0)                                                    AS avg_accuracy
           FROM game_sessions
           WHERE user_id = %s AND finished_at IS NOT NULL''',
        (user_id,)
    )
    row = cursor.fetchone()
    return row if row else {'games': 0, 'total_score': 0, 'avg_accuracy': 0}


def get_class_performance() -> list[dict]:
    """Retorna todos os alunos com estatísticas de desempenho."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        '''SELECT
             u.id, u.full_name,
             COUNT(DISTINCT gs.id)                              AS games,
             COALESCE(ROUND(AVG(
               CASE WHEN gs.total_q > 0
                    THEN gs.correct / gs.total_q * 100 END
             ), 0), 0)                                         AS avg_accuracy,
             MAX(gs.finished_at)                               AS last_game
           FROM users u
           LEFT JOIN game_sessions gs ON gs.user_id = u.id AND gs.finished_at IS NOT NULL
           WHERE u.role = 'aluno' AND u.active = TRUE
           GROUP BY u.id, u.full_name
           ORDER BY avg_accuracy DESC'''
    )
    return cursor.fetchall()


def get_student_history(user_id: int) -> list[dict]:
    """Retorna o histórico de partidas de um aluno específico."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        '''SELECT
             gs.id, gs.difficulty, gs.score,
             gs.correct, gs.total_q, gs.finished_at
           FROM game_sessions gs
           WHERE gs.user_id = %s AND gs.finished_at IS NOT NULL
           ORDER BY gs.finished_at DESC
           LIMIT 20''',
        (user_id,)
    )
    return cursor.fetchall()


def get_questions_with_accuracy() -> list[dict]:
    """Retorna questões ativas com % de acerto calculado."""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        '''SELECT
             q.id, q.type, q.difficulty, q.question_text,
             COUNT(ga.id)                                           AS total_answers,
             COALESCE(ROUND(AVG(ga.is_correct) * 100, 0), NULL)    AS accuracy
           FROM questions q
           LEFT JOIN game_answers ga ON ga.question_id = q.id
           WHERE q.active = TRUE
           GROUP BY q.id, q.type, q.difficulty, q.question_text
           ORDER BY accuracy IS NULL, accuracy ASC'''
    )
    return cursor.fetchall()
