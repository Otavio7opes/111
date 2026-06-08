-- LabQuiz · Dados iniciais
-- Execute APÓS o schema.sql
-- mysql -u root -p labquiz < database/seed.sql

-- Usuários de teste (senhas em bcrypt — trocar antes de produção)
-- Senha 'prof1234' e '1234' respectivamente
INSERT INTO users (username, full_name, role, password) VALUES
('professor', 'Profa. Maria do Socorro',  'professor', '$2b$12$GifOfcKKSkm3Hb1lZWzGtumtho4hhzlTymB1w58hkF4kAhzKYW0x2'),
('aluno1',    'Aluno Teste',              'aluno',     '$2b$12$aod44GGmIPkChA82kYK6L.nZKBOqsqzKEHDtIpHhyLob1SvW9d7q6');
-- ATENÇÃO: gere hashes reais com: python -c "import bcrypt; print(bcrypt.hashpw(b'sua_senha', bcrypt.gensalt()).decode())"

-- Questões base (imagens a adicionar em assets/images/lab/)
INSERT INTO questions (type, difficulty, question_text, image_path, hint_text, created_by) VALUES
('identificacao', 'facil',   'Qual é o nome deste material de laboratório?',          'bequer.png',      'Recipiente cilíndrico com bico, usado para aquecer e misturar soluções.',           1),
('identificacao', 'facil',   'Como se chama este material de vidro cônico?',          'erlenmeyer.png',  'Muito usado em titulações por sua estabilidade ao agitar.',                         1),
('funcao',        'medio',   'Para que serve a Bureta?',                              'bureta.png',      'Usada em análises quantitativas, especialmente na técnica de titulação.',            1),
('funcao',        'medio',   'Qual é a função da cápsula de porcelana?',              'capsula.png',     'Usada para evaporar e secar sólidos com aquecimento direto.',                       1),
('associacao',    'medio',   'Qual conjunto de materiais é usado na filtração simples?', 'filtracao.png', 'Combina funil de vidro cônico com papel poroso para separar sólido de líquido.',   1),
('identificacao', 'facil',   'Como se chama este equipamento de medição de temperatura?', 'termometro.png', 'Mede a temperatura de substâncias, geralmente em graus Celsius.',              1),
('sistema',       'dificil', 'Qual sistema experimental utiliza o condensador de Liebig?', 'destilacao.png', 'Separa componentes de uma mistura líquida por diferença de pontos de ebulição.', 1),
('sistema',       'dificil', 'Qual montagem é usada na extração por arraste a vapor?', 'arraste.png',    'Usa vapor de água para arrastar compostos orgânicos voláteis.',                      1);

-- Alternativas — questão 1 (béquer)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(1, 'Béquer',            TRUE),
(1, 'Erlenmeyer',        FALSE),
(1, 'Proveta',           FALSE),
(1, 'Balão Volumétrico', FALSE);

-- Alternativas — questão 2 (erlenmeyer)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(2, 'Erlenmeyer',  TRUE),
(2, 'Béquer',      FALSE),
(2, 'Kitassato',   FALSE),
(2, 'Balão de Fundo Chato', FALSE);

-- Alternativas — questão 3 (bureta)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(3, 'Medir volumes precisos em titulações', TRUE),
(3, 'Aquecer substâncias',                  FALSE),
(3, 'Filtrar sólidos',                      FALSE),
(3, 'Pesar amostras',                       FALSE);

-- Alternativas — questão 4 (cápsula de porcelana)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(4, 'Evaporar e secar sólidos com aquecimento', TRUE),
(4, 'Armazenar reagentes líquidos',             FALSE),
(4, 'Medir volumes de líquidos',                FALSE),
(4, 'Filtrar precipitados',                     FALSE);

-- Alternativas — questão 5 (filtração)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(5, 'Funil de vidro + papel de filtro', TRUE),
(5, 'Bureta + suporte universal',       FALSE),
(5, 'Bico de Bunsen + tripé',           FALSE),
(5, 'Balão + condensador de Liebig',    FALSE);

-- Alternativas — questão 6 (termômetro)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(6, 'Termômetro',  TRUE),
(6, 'Densímetro',  FALSE),
(6, 'pHmetro',     FALSE),
(6, 'Barômetro',   FALSE);

-- Alternativas — questão 7 (destilação)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(7, 'Destilação simples',       TRUE),
(7, 'Filtração a vácuo',        FALSE),
(7, 'Cristalização',            FALSE),
(7, 'Extração por solvente',    FALSE);

-- Alternativas — questão 8 (arraste a vapor)
INSERT INTO options (question_id, option_text, is_correct) VALUES
(8, 'Extração por arraste a vapor', TRUE),
(8, 'Destilação fracionada',        FALSE),
(8, 'Recristalização',              FALSE),
(8, 'Cromatografia',                FALSE);
