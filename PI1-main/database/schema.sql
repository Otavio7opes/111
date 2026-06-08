-- LabQuiz · Schema do Banco de Dados
-- Execute este arquivo para criar todas as tabelas do zero.
-- mysql -u root -p < database/schema.sql

-- Banco de dados gerenciado pela Aiven (defaultdb).
-- Não é necessário CREATE DATABASE nem USE aqui;
-- a conexão já aponta para o banco correto via .env.

-- ──────────────────────────────────
-- Usuários (alunos e professores)
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS users (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  username    VARCHAR(50)  UNIQUE NOT NULL,
  password    VARCHAR(255) NOT NULL,        -- bcrypt hash, NUNCA texto claro
  full_name   VARCHAR(100) NOT NULL,
  role        ENUM('aluno','professor') DEFAULT 'aluno',
  created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
  last_access DATETIME,
  active      BOOLEAN DEFAULT TRUE
);

-- ──────────────────────────────────
-- Questões
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS questions (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  type          ENUM('identificacao','funcao','associacao','sistema') NOT NULL,
  difficulty    ENUM('facil','medio','dificil') NOT NULL,
  question_text TEXT NOT NULL,
  image_path    VARCHAR(255),
  hint_text     VARCHAR(500),
  created_by    INT,
  created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
  active        BOOLEAN DEFAULT TRUE,
  FOREIGN KEY (created_by) REFERENCES users(id)
);

-- ──────────────────────────────────
-- Alternativas de cada questão
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS options (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  question_id INT NOT NULL,
  option_text VARCHAR(300) NOT NULL,
  is_correct  BOOLEAN DEFAULT FALSE,
  FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

-- ──────────────────────────────────
-- Sessões de jogo
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS game_sessions (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  user_id     INT NOT NULL,
  difficulty  ENUM('facil','medio','dificil') NOT NULL,
  score       INT DEFAULT 0,
  total_q     INT DEFAULT 5,
  correct     INT DEFAULT 0,
  wrong       INT DEFAULT 0,
  started_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
  finished_at DATETIME,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- ──────────────────────────────────
-- Respostas individuais
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS game_answers (
  id             INT AUTO_INCREMENT PRIMARY KEY,
  session_id     INT NOT NULL,
  question_id    INT NOT NULL,
  chosen_option  INT,           -- NULL = tempo esgotado
  is_correct     BOOLEAN,
  time_taken_sec INT,
  points_earned  INT DEFAULT 0,
  FOREIGN KEY (session_id)    REFERENCES game_sessions(id),
  FOREIGN KEY (question_id)   REFERENCES questions(id),
  FOREIGN KEY (chosen_option) REFERENCES options(id)
);

-- ──────────────────────────────────
-- Ajudas utilizadas
-- ──────────────────────────────────
CREATE TABLE IF NOT EXISTS hints_used (
  id          INT AUTO_INCREMENT PRIMARY KEY,
  session_id  INT NOT NULL,
  question_id INT NOT NULL,
  hint_type   ENUM('eliminate','dica') NOT NULL,
  FOREIGN KEY (session_id)  REFERENCES game_sessions(id),
  FOREIGN KEY (question_id) REFERENCES questions(id)
);
