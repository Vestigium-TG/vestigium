# Vestigium

## 1. Nome do sistema e descrição

**Vestigium** é uma aplicação web para **organizar investigações de conteúdo e apoiar a análise crítica de afirmações**. O usuário autenticado cria uma investigação, informa uma URL ou um texto, recebe do serviço de IA uma lista de afirmações potencialmente verificáveis e, a partir delas, registra fontes, evidências, reflexões e uma conclusão própria.

O sistema resolve o problema de **perder o rastro de uma análise**: em vez de espalhar links, anotações e conclusões em vários lugares, o Vestigium mantém tudo associado a uma investigação, com histórico e separação dos dados por usuário.

**Público-alvo:** estudantes, pesquisadores, jornalistas e qualquer pessoa que precise verificar afirmações e documentar o próprio raciocínio, sem delegar à IA a decisão final sobre o que é verdadeiro ou falso.

Funcionalidades principais:

- cadastro, login e encerramento de sessão;
- criação, consulta, visualização, alteração e exclusão de investigações;
- investigação a partir de URL ou texto;
- identificação de afirmações com Gemini;
- pesquisa e seleção de fontes;
- registro de perguntas orientadoras, evidências, reflexões e conclusão.

---

## 2. Integrantes

| Integrante | RA | Turno |
| --- | --- | --- |
| Erick Diego de Jesus Soares | 2040482412029 | Vespertino |
| Diego Lopes Sakata | 2040482613004 | Noturno |
| Vinicius Leon Melo Tavares | 2040482412021 | Vespertino |
| Dennis Ramos da Silva | 2040482412032 | Vespertino |

---

## 3. Tecnologias e versões

| Camada | Tecnologia | Versão |
| --- | --- | --- |
| Linguagem (frontend) | JavaScript / Node.js | Node 24 (imagem de build) |
| Frontend | React | 19.2.8 |
| Frontend | React Router DOM | 7.18.3 |
| Frontend | Vite | 8.2.2 |
| Frontend | Axios | 1.20.0 |
| Frontend | Font Awesome | 7.3.1 (ícones) / 3.5.0 (React) |
| Servidor web | Nginx | 1.30.4 (Alpine) |
| Linguagem (backend) | Python | 3.14 local (`.python-version`) / 3.12 na imagem Docker |
| Backend | FastAPI | 0.141.1 ou superior |
| Backend | Uvicorn | 0.52.4 ou superior |
| Backend | Pydantic | 2.13.5 ou superior |
| Backend | psycopg2-binary | 2.9.12 ou superior |
| Backend | bcrypt | 4.2.0 ou superior |
| IA | Google Gemini (`google-genai`) | 2.25.0 ou superior |
| Banco de dados | PostgreSQL | 17 |
| Orquestração | Docker Compose | Compose v2 |
| Controle de versão | Git + GitHub | — |

As versões exatas das dependências estão em `frontend/package-lock.json` e `backend/uv.lock`.

---

## 4. Pré-requisitos e passo a passo de execução

### Pré-requisitos

- Git;
- Docker com o plugin Compose (`docker compose version`);
- chave de API do Google Gemini;
- portas locais livres: `8080` (frontend), `8000` (API) e `5432` (banco).

### Execução com Docker Compose (recomendado)

```bash
git clone https://github.com/Vestigium-TG/vestigium.git
cd vestigium
cp .env.example .env
```

Edite o arquivo `.env` e informe sua chave:

```dotenv
GEMINI_API_KEY=sua-chave-aqui
```

Suba os serviços:

```bash
docker compose pull
docker compose up -d
docker compose ps
```

Acessos:

- **Aplicação:** http://localhost:8080
- **Documentação da API (Swagger):** http://localhost:8000/docs
- **Banco:** PostgreSQL em `localhost:5432`, banco `vestigium`, usuário `postgres`, senha `postgres`

Comandos úteis:

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose down          # para os containers (mantém o banco)
docker compose down -v       # para os containers e apaga o volume do banco
```

> O `docker-compose.yml` usa imagens publicadas (`docker.io/vinilmt/vestigium_*`). Para rebuilding local, descomente as linhas `build:` e execute `docker compose up -d --build`.

### Execução local sem Docker (desenvolvimento)

Banco (via Docker):

```bash
docker compose up -d database
```

Backend:

```bash
cd backend
uv sync
export DATABASE_URL='postgresql://postgres:postgres@localhost:5432/vestigium'
export GEMINI_API_KEY='sua-chave-aqui'
uv run uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Frontend (em outro terminal):

```bash
cd frontend
npm ci
VITE_API_URL=http://localhost:8000 npm run dev
```

Acesse http://localhost:5173. O build de produção é gerado com `npm run build` e o lint com `npm run lint`.

---

## 5. Usuários e senhas de teste, por perfil

O sistema não possui papéis fixos no cadastro; todos os usuários autenticados têm acesso às mesmas funcionalidades. Os perfis abaixo são usados para distinguir os cenários de isolamento de dados entre contas.

| Perfil | E-mail | Senha |
| --- | --- | --- |
| Usuário comum (cadastro/login) | `usuario.teste@gmail.com` | `Teste@123` |
| Segundo usuário (isolamento) | `usuario2.teste@gmail.com` | `Teste@123` |

Se o banco estiver vazio, crie as contas pela tela de cadastro em http://localhost:8080/register usando os e-mails acima. Caso o e-mail já exista, apenas faça login.

Dados inválidos usados nos testes: `usuario.teste` (e-mail sem `@`), senha `123` e e-mail `inexistente@gmail.com`.

Para a Sprint 3 são necessários, além disso: uma investigação válida com afirmação cadastrada, uma consulta de pesquisa externa e identificadores inválidos ou pertencentes a outro usuário para os testes de acesso e integridade.

Para a Sprint 4 são necessários: investigação com afirmação e pelo menos uma fonte, trecho e descrição de evidência, reflexões de teste, texto de conclusão e IA simulada com respostas controladas por cenário.

---

## 6. Como executar os testes

Os testes são manuais: com a aplicação no ar (seção 4), as contas da seção 5 e a `GEMINI_API_KEY` configurada, abra http://localhost:8080 e execute os casos abaixo conforme os passos dos planos de teste das Sprints 1 a 4. Registre as evidências fora do repositório.

### Matriz — Sprint 1 (UC01 a UC03)

| ID | UC | Cenário | Tipo |
| --- | --- | --- | --- |
| CT-UC01-01 | UC01 | Cadastro com e-mail e senha válidos | Unitário / UI / Aceitação |
| CT-UC01-02 | UC01 | Cadastro com e-mail já cadastrado | Integração / UI |
| CT-UC01-03 | UC01 | Cadastro com e-mail em formato inválido | Unitário / UI |
| CT-UC01-04 | UC01 | Cadastro com senha fora dos critérios mínimos | Unitário / UI |
| CT-UC02-01 | UC02 | Login com credenciais válidas | Integração / UI / Aceitação |
| CT-UC02-02 | UC02 | Login com e-mail não cadastrado | Integração / UI |
| CT-UC02-03 | UC02 | Login com senha incorreta | Integração / UI |
| CT-UC03-01 | UC03 | Encerramento de sessão com usuário autenticado | Integração / UI / Aceitação |
| CT-UC03-02 | UC03 | Acesso a funcionalidade protegida após logout | Integração / UI / Aceitação |
| CT-UC03-03 | UC03 | Encerramento com sessão expirada ou inválida | Integração / UI |

### Matriz — Sprint 2 (UC04 a UC06)

| ID | UC | Cenário | Tipo |
| --- | --- | --- | --- |
| CT-UC04-01 | UC04 | Criação de investigação com dados válidos | Integração / UI / Aceitação |
| CT-UC04-02 | UC04 | Consulta das investigações do usuário | Integração / UI / Aceitação |
| CT-UC04-03 | UC04 | Visualização de investigação existente | Integração / UI / Aceitação |
| CT-UC04-04 | UC04 | Alteração de investigação com dados válidos | Integração / UI / Aceitação |
| CT-UC04-05 | UC04 | Exclusão de investigação existente | Integração / UI / Aceitação |
| CT-UC04-06 | UC04 | Operação com dados inválidos | Unitário / UI |
| CT-UC05-01 | UC05 | Investigação de conteúdo por URL válida | Integração / UI / Aceitação |
| CT-UC05-02 | UC05 | Investigação de conteúdo por texto | Integração / UI / Aceitação |
| CT-UC05-03 | UC05 | Apresentação das afirmações identificadas | Integração / UI / Aceitação |
| CT-UC05-04 | UC05 | Submissão sem conteúdo válido | Unitário / UI |
| CT-UC05-05 | UC05 | Conteúdo sem afirmações relevantes | Integração / UI |
| CT-UC06-01 | UC06 | Identificação de afirmações em conteúdo válido | Integração / UI / Aceitação |
| CT-UC06-02 | UC06 | Conteúdo sem afirmações relevantes | Integração / UI |
| CT-UC06-03 | UC06 | Serviço de IA indisponível | Integração / UI |

### Matriz — Sprint 3 (UC07 a UC09)

| ID | UC | Cenário | Tipo |
| --- | --- | --- | --- |
| CT-UC07-01 | UC07 | Acesso à afirmação e continuidade da investigação | Integração / UI / Aceitação |
| CT-UC07-02 | UC07 | Execução do fluxo completo de investigação | Integração / UI / Aceitação |
| CT-UC08-01 | UC08 | Consulta e geração de perguntas orientadoras | Integração / UI / Aceitação |
| CT-UC08-02 | UC08 | Tratamento de falhas na geração de perguntas | Integração / UI |
| CT-UC09-01 | UC09 | Sugestões de pesquisa e busca de fontes externas | Integração / UI / Aceitação |
| CT-UC09-02 | UC09 | Seleção, registro e consulta de fontes | Integração / UI / Aceitação |
| CT-UC09-03 | UC09 | Tratamento de falhas na pesquisa externa | Integração / UI |
| CT-UC09-04 | UC09 | Validação de acesso e integridade dos dados | Integração / Aceitação |

### Matriz — Sprint 4 (UC10 a UC12)

| ID | UC | Cenário | Tipo |
| --- | --- | --- | --- |
| CT-UC10-01 | UC10 | Registro e listagem de evidência válida | UI / Aceitação |
| CT-UC10-02 | UC10 | Validação de campos obrigatórios | UI |
| CT-UC10-03 | UC10 | Vínculo somente com fonte da mesma investigação | UI |
| CT-UC10-04 | UC10 | Remoção de evidência | UI |
| CT-UC10-05 | UC10 | Acesso de outro usuário e endereços inexistentes | UI |
| CT-UC11-01 | UC11 | Registro, listagem e remoção de reflexão | UI / Aceitação |
| CT-UC11-02 | UC11 | Validação de reflexão vazia | UI |
| CT-UC11-03 | UC11 | Análise da IA com citações válidas | UI / Aceitação |
| CT-UC11-04 | UC11 | Análise sem veredito de verdade ou falsidade | UI |
| CT-UC11-05 | UC11 | Análise sem evidências nem fontes | UI |
| CT-UC11-06 | UC11 | Falhas da IA durante a análise | UI |
| CT-UC11-07 | UC11 | Acesso de outro usuário à reflexão e à análise | UI |
| CT-UC12-01 | UC12 | Conclusão inexistente e existente | UI / Aceitação |
| CT-UC12-02 | UC12 | Bloqueio da conclusão sem reflexão | UI / Aceitação |
| CT-UC12-03 | UC12 | Criação e atualização da conclusão | UI / Aceitação |
| CT-UC12-04 | UC12 | Acesso de outro usuário e conclusão única | UI / Aceitação |
| CT-FL-01 | UC10 a UC12 | Fluxo completo da investigação | Aceitação |

---

## 7. Links

| Recurso | Link |
| --- | --- |
| Vídeo de apresentação | https://www.youtube.com/watch?v=KT1559NFsbA |
| Protótipo no Figma | https://www.figma.com/design/XeXxCkyd4lYIh6wo46IWer/Untitled?node-id=62-216 |
| Repositório do projeto | https://github.com/Vestigium-TG/vestigium |
| Acesso local | http://localhost:8080 |
| Documentação da API | http://localhost:8000/docs |
