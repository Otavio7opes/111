# LabQuiz

**Jogo educativo de identificação de materiais de laboratório**  
ETEC Júlio de Mesquita · Disciplina: Química Geral e Experimental  
Professora orientadora: Maria do Socorro Sousa da Silva

---

## Sobre o Projeto

LabQuiz é um aplicativo **desktop** desenvolvido em **Python com PyQt6** que permite aos alunos do 1º ano do técnico em Química praticarem a identificação de vidrarias e utensílios de laboratório de forma interativa.

- Sistema de quiz com timer, pontuação e ajudas
- Painel do professor com relatórios de desempenho da turma
- Banco de dados MySQL para persistência de dados
- Aplicativo desktop — sem necessidade de navegador ou internet

---

## Tecnologias

| Tecnologia | Versão | Função |
|---|---|---|
| Python | 3.11+ | Linguagem principal |
| PyQt6 | 6.6+ | Interface gráfica desktop |
| MySQL | 8.x | Banco de dados |
| mysql-connector-python | 8.3+ | Driver MySQL |
| bcrypt | 4.1+ | Hash seguro de senhas |
| Pillow | 10.0+ | Processamento de imagens |
| python-dotenv | 1.0+ | Variáveis de ambiente |

---

## Estrutura do Projeto

```
labquiz/
├── main.py                    # Ponto de entrada
├── config.py                  # Configurações do banco (usa .env)
├── requirements.txt
│
├── database/
│   ├── connection.py          # Singleton de conexão MySQL
│   ├── schema.sql             # DDL — criar banco do zero
│   ├── seed.sql               # Questões iniciais
│   └── queries/
│       ├── auth_queries.py
│       ├── game_queries.py
│       └── report_queries.py
│
├── logic/
│   ├── auth.py                # Autenticação com bcrypt
│   ├── game.py                # Lógica da partida
│   └── scoring.py             # Cálculo de pontuação
│
├── ui/
│   ├── main_window.py         # Janela principal + QStackedWidget
│   ├── styles/
│   │   ├── theme.py           # Constantes de cor, fonte e geometria
│   │   └── qss/               # Qt Style Sheets por componente
│   ├── widgets/               # Widgets reutilizáveis
│   └── screens/               # Telas da aplicação
│       ├── login_screen.py
│       ├── home_screen.py
│       ├── game_screen.py
│       ├── result_screen.py
│       └── teacher/           # Painel do professor
│
└── assets/
    ├── fonts/                 # Playfair Display + Inter (.ttf)
    └── images/lab/            # Imagens dos materiais
```

---

## Instalação e Execução

### 1. Instalar o Python 3.11+

Baixe em [python.org/downloads](https://www.python.org/downloads/) e instale.  
Durante a instalação, marque **"Add Python to PATH"**.

Verifique:
```bash
python --version
```

### 2. Instalar o MySQL 8

Baixe o **MySQL Installer** em [dev.mysql.com/downloads/installer](https://dev.mysql.com/downloads/installer/).

Durante a instalação:
- Escolha **"Developer Default"** ou no mínimo **MySQL Server + MySQL Workbench**
- Defina uma senha para o usuário `root` — guarde ela, será usada no `.env`
- Deixe a porta padrão **3306**

### 3. Clonar o repositório

```bash
git clone https://github.com/SEU_USUARIO/labquiz.git
cd labquiz
```

### 4. Criar ambiente virtual e instalar dependências

```bash
python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt
```

### 5. Criar o arquivo .env

Crie um arquivo chamado `.env` na raiz do projeto (nunca commite este arquivo):

```env
DB_HOST=localhost
DB_PORT=3306
DB_NAME=labquiz
DB_USER=root
DB_PASSWORD=SUA_SENHA_DO_MYSQL
```

Substitua `SUA_SENHA_DO_MYSQL` pela senha que você definiu na instalação do MySQL.

### 6. Criar o banco de dados

Abra o **MySQL Workbench**, conecte-se ao servidor local e execute:

**Opção A — pelo Workbench:**
1. Vá em `File > Open SQL Script`
2. Abra `database/schema.sql` e clique em Execute (raio)
3. Depois abra e execute `database/seed.sql`

**Opção B — pelo terminal:**
```bash
mysql -u root -p < database/schema.sql
mysql -u root -p labquiz < database/seed.sql
```

### 7. Gerar as senhas dos usuários de teste

O `seed.sql` insere usuários com **hashes de espaço reservado**. Você precisa atualizar as senhas para o bcrypt real. Com o ambiente virtual ativo, execute:

```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'prof1234', bcrypt.gensalt()).decode())"
```
Copie o hash gerado e execute no Workbench:
```sql
UPDATE labquiz.users SET password = 'HASH_GERADO_AQUI' WHERE username = 'professor';
```

Repita para o aluno (`1234`):
```bash
python -c "import bcrypt; print(bcrypt.hashpw(b'1234', bcrypt.gensalt()).decode())"
```
```sql
UPDATE labquiz.users SET password = 'HASH_GERADO_AQUI' WHERE username = 'aluno1';
```

### 8. Baixar as fontes (opcional)

Sem as fontes o app usa Segoe UI — funciona normalmente.  
Para o visual completo, baixe do [Google Fonts](https://fonts.google.com/) e coloque os `.ttf` em `assets/fonts/`:
- **Playfair Display** — Bold, Black, Bold Italic
- **Inter** — Regular, Medium, SemiBold

### 9. Executar

```bash
python main.py
```

---

## Usuários de Teste (após executar o passo 7)

| Usuário | Senha | Papel |
|---|---|---|
| `professor` | `prof1234` | Professor |
| `aluno1` | `1234` | Aluno |

---

## Lógica de Pontuação

```
Pontos = Base + Bônus de Velocidade − Penalidades de Ajuda

Base:        Fácil=100 · Médio=150 · Difícil=200
Velocidade:  até +50% se responder em menos da metade do tempo
Penalidades: Dica −20% · Eliminar −15%
Mínimo:      10 pontos
```

---

## Contribuindo

1. Crie uma branch a partir de `main`: `git checkout -b feature/nome-da-feature`
2. Faça seus commits com mensagens claras em português
3. Abra um Pull Request descrevendo o que foi feito

### Convenção de commits

```
feat: adiciona tela de resultado
fix: corrige timer não pausando ao responder
style: ajusta cores dos botões de alternativa
db: adiciona índice na tabela game_answers
```

---

## Equipe

| Nome | Função |
|---|---|
| *(adicionar membros)* | Desenvolvimento |
| Profa. Maria do Socorro Sousa da Silva | Orientação pedagógica |

---

*ETEC Júlio de Mesquita · Centro Paula Souza*
