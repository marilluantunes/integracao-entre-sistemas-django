# Integração SUAP–Moodle

![CI](https://github.com/marilluantunes/integracao-entre-sistemas-django/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Django](https://img.shields.io/badge/Django-6.0-092E20)
![DRF](https://img.shields.io/badge/Django_REST_Framework-3.16-A30000)

**Desenvolvido por:** Maria Luiza Antunes

API REST em Django que integra um sistema acadêmico (**SUAP**) a uma
plataforma de aprendizagem (**Moodle**): funcionários cadastram pessoas
no SUAP, alunos criam o próprio acesso ao Moodle por um fluxo de
autoatendimento, professores definem avaliações e lançam notas, e cada
aluno consulta seu boletim com média ponderada.

![Guia da API](docs/imagens/01-guia-api.png)

![Boletim com média ponderada](docs/imagens/03-boletim.png)

## API online (demonstração)

A API está publicada e pode ser testada pelo navegador:

- **Guia da API:** https://integracao-suap-moodle.onrender.com/api/
- **Documentação (Swagger):** https://integracao-suap-moodle.onrender.com/api/docs/
- **Status da API:** https://integracao-suap-moodle.onrender.com/health/

Para testar o boletim, faça login em
https://integracao-suap-moodle.onrender.com/api/login-moodle/
com o usuário de demonstração:

- **CPF:** `00000000002`
- **Senha:** `demo12345`

O login devolve o link do boletim do aluno de demonstração, com a
disciplina Banco de Dados e a média ponderada calculada.

> A demonstração roda no plano gratuito do Render: na primeira
> visita depois de um tempo sem acessos, ela pode levar até um
> minuto para acordar.

![DER do projeto](DER.png)

## Como funciona

O SUAP é a **fonte da verdade** dos dados acadêmicos. O Moodle guarda
um **espelho local** do aluno, criado automaticamente no cadastro:

1. Um funcionário cadastra a pessoa no SUAP (`PessoaSUAP`, com `tipo`:
   aluno, professor ou funcionário).
2. O aluno solicita acesso ao Moodle informando o CPF; a API confere
   se ele existe no SUAP e se ainda não tem conta no Moodle.
3. O aluno cria sua senha. A API cria o usuário no Django, atribui o
   grupo correspondente ao `tipo`, espelha o aluno no Moodle
   (`AlunoMoodle`) e cria a **vinculação** entre os dois sistemas.
4. Funcionários matriculam alunos em disciplinas (**inscrições**, com
   controle de vagas).
5. O professor responsável define as **avaliações** da sua disciplina
   (título, peso e data) e lança as **notas** de cada inscrição.
6. O aluno faz login e consulta o **boletim**, com a média ponderada
   por disciplina. Cada inscrição mantém seu próprio histórico: se
   for trancada ou concluída, as notas dela continuam guardadas.

## Modelo de dados (DER)

| Entidade | Papel |
|----------|-------|
| `PessoaSUAP` | Pessoa no sistema acadêmico: identidade, `tipo` (aluno/professor/funcionário) e ligação com o `User` do Django |
| `AlunoMoodle` | Espelho local do aluno no Moodle (cópia de trabalho dos dados do SUAP), com `ultimo_acesso` |
| `Vinculacao` | Ligação 1:1 entre a pessoa do SUAP e o aluno do Moodle |
| `Disciplina` | Disciplina do SUAP, com `vagas` e professor responsável |
| `Inscricao` | Matrícula do aluno na disciplina: status (`ativa`, `trancada`, `concluida`, `cancelada`), controle de vagas e histórico de notas |
| `Avaliacao` | Avaliação definida pelo professor da disciplina, com `peso` para a média ponderada |
| `Nota` | Nota de uma inscrição em uma avaliação (0 a 10) |


## Regras de negócio

- **Vagas:** uma disciplina só aceita novas inscrições ativas até o
  limite de `vagas`; inscrições trancadas liberam a vaga.
- **Média ponderada:** o boletim calcula
  `Σ(nota × peso) ÷ Σ(peso)` por disciplina.
- **Consistência:** uma nota só é aceita se a avaliação pertencer à
  disciplina da inscrição, e o valor deve estar entre 0 e 10.
- **Permissões:** o boletim exige login: aluno vê só o próprio;
  professor e funcionário veem qualquer um. Notas e avaliações só
  podem ser criadas por professores; escrita nos cadastros é de
  funcionários (leitura é liberada para usuários autenticados).
- **Grupos sincronizados:** o grupo do Django (`Alunos`,
  `Professores`, `Funcionários`) é atribuído a partir do `tipo` da
  pessoa no SUAP na criação da conta.

## Endpoints principais

| Método e rota | Descrição |
|---------------|-----------|
| `GET /api/` | Guia de uso da API |
| `GET /health/` | Status da API para monitoramento (sem login) |
| `POST /api/solicitar-acesso-moodle/` | Etapa 1 do cadastro: verifica o CPF no SUAP |
| `POST /api/criar-senha/` | Etapa 2: cria senha, conta no Moodle e vinculação |
| `POST /api/login-moodle/` | Login do aluno (atualiza `ultimo_acesso`) |
| `GET /api/boletim/<id>/` | Boletim com média ponderada |
| `/api/sistema-1/` | CRUD de pessoas do SUAP |
| `/api/sistema-2/` | CRUD de alunos do Moodle |
| `/api/disciplinas/` | CRUD de disciplinas (com `vagas_ocupadas` e professor) |
| `/api/inscricoes/` | CRUD de inscrições |
| `/api/avaliacoes/` | CRUD de avaliações (professores) |
| `/api/notas/` | CRUD de notas (professores) |
| `/api/vinculacoes/` | Consulta de vinculações |
| `GET /api/docs/` | Documentação Swagger (drf-spectacular) |
| `GET /api/schema/` | Schema OpenAPI |

## Tecnologias

- Python · Django 6.0 · Django REST Framework 3.16
- drf-spectacular (documentação OpenAPI/Swagger)
- SQLite (banco de desenvolvimento)
- Git/GitHub

## Como rodar

```bash
git clone https://github.com/marilluantunes/integracao-entre-sistemas-django.git
cd integracao-entre-sistemas-django

python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # Linux/Mac

pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Depois abra `http://127.0.0.1:8000/api/` (guia) e
`http://127.0.0.1:8000/api/docs/` (Swagger).

As variáveis de ambiente aceitas pelo projeto estão listadas em
[`.env.example`](.env.example): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`
e `DJANGO_ALLOWED_HOSTS`. Sem elas, o projeto usa os valores de
desenvolvimento.

> Professores e funcionários ainda são criados manualmente (admin ou
> shell): crie a pessoa no SUAP com o `tipo` correspondente e um
> usuário no grupo `Professores` ou `Funcionários`. Para um acesso
> total de administração, use `python manage.py createsuperuser`.

## Testes

A suíte automatizada em `integracao/tests.py` tem 9 testes e cobre o
fluxo completo: cadastro com espelho e vinculação, login, controle de
vagas, notas inválidas recusadas, média ponderada do boletim,
permissões de acesso e a rota de saúde `/health/`.
A cada push, o GitHub Actions roda a suíte e o selo de CI no topo mostra
o resultado. Para rodar localmente: `python manage.py test`.

O relatório detalhado dos testes de ponta a ponta, com fotos da
aplicação rodando, está em [`docs/testes.md`](docs/testes.md).

## Estrutura do projeto

```
sistema_1/    # SUAP: PessoaSUAP (fonte da verdade)
sistema_2/    # Moodle: AlunoMoodle (espelho local)
integracao/   # Vinculacao, Disciplina, Inscricao, Avaliacao, Nota, fluxo de cadastro e boletim
projeto/      # settings, urls e guia da API
docs/         # relatório de testes e imagens
```

## Status

Em desenvolvimento. O DER atual (inscrições, avaliações com peso,
vagas e professor responsável) está implementado e testado, com
testes automatizados rodando no CI a cada push. A API está
publicada no Render com dados de demonstração.

Próximos passos planejados: sincronizar atualizações do SUAP para o
espelho do Moodle, período/semestre nas inscrições, automatizar a
criação de professores e funcionários, ampliar os testes de
permissão e migrar o banco de demonstração para PostgreSQL.
