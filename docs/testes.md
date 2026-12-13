# Testes da API

Relatório de testes executados em 13/12/2026 sobre a versão atual do projeto,
rodando o projeto de verdade (Django 6.0.2, SQLite, `runserver` local).
Foram testados o fluxo completo de cadastro, as novas entidades do
DER (`Inscricao` e `Avaliacao`), o controle de vagas, as
permissões e a migração de um banco antigo (versão da `main`) para o
DER atual sem perda de dados.

## Resultado geral

**23 de 23 testes passaram.**

![Saída dos testes no terminal](imagens/06-testes-terminal.png)

## O que foi testado

| # | Teste | Resultado |
|---|-------|-----------|
| 1 | Verificar CPF no SUAP (`POST /api/solicitar-acesso-moodle/`) | ✅ 200 |
| 2 | Criar senha e conta no Moodle (`POST /api/criar-senha/`) | ✅ 201 |
| 3 | Aluno espelhado no Moodle com os dados do SUAP | ✅ |
| 4 | Vinculação SUAP–Moodle criada automaticamente | ✅ |
| 5 | Email completado no SUAP quando estava vazio | ✅ |
| 6 | Pessoa do SUAP ligada ao `User` do Django | ✅ |
| 7 | Grupo `Alunos` atribuído a partir do `tipo` | ✅ |
| 8 | Login no Moodle (`POST /api/login-moodle/`) | ✅ 200 |
| 9 | `ultimo_acesso` atualizado no login | ✅ |
| 10 | Criar inscrição (`POST /api/inscricoes/`, funcionário) | ✅ 201 |
| 11 | Controle de vagas: 2ª inscrição recusada com `vagas=1` | ✅ 400 |
| 12 | Professor cria avaliação (`POST /api/avaliacoes/`) | ✅ 201 |
| 13 | Lançar nota (Prova 1 = 8, peso 2) | ✅ 201 |
| 14 | Lançar nota (Trabalho final = 10, peso 3) | ✅ 201 |
| 15 | Nota com avaliação de outra disciplina recusada | ✅ 400 |
| 16 | Nota acima de 10 recusada | ✅ 400 |
| 17 | Boletim com média ponderada: (8×2 + 10×3) ÷ 5 = **9,2** | ✅ |
| 18 | Aluno não pode criar avaliação (permissão) | ✅ 403 |
| 19 | Inscrição trancada mantém o histórico de notas no boletim | ✅ |

## Migração de banco antigo (sem perda de dados)

Um banco no formato antigo (modelos `AlunoSistema1`/`AlunoSistema2`,
nota ligada direto em aluno + disciplina) foi migrado para o DER atual:

- pessoa e aluno preservados (renomeação de modelos, não recriação);
- vinculação preservada;
- a nota antiga (7,5) foi convertida: criou-se a `Inscricao` do
  aluno na disciplina e uma `Avaliacao` "Nota migrada", e a nota
  passou a apontar para as duas;
- disciplina preservada, com `vagas=0` e professor vazio até ser
  definido.

## Falha de segurança encontrada e corrigida

A foto do boletim revelou um problema: a `BoletimView` não tinha
`permission_classes`, então **qualquer pessoa sem login** podia abrir
`/api/boletim/<id>/` e ver nome, matrícula, email e notas de qualquer
aluno, bastando trocar o número. Corrigido: o boletim agora exige
login, aluno só vê o próprio boletim, e professor/funcionário veem
qualquer um. Testes novos:

| # | Teste | Resultado |
|---|-------|-----------|
| 20 | Boletim sem login bloqueado | ✅ 403 |
| 21 | Aluno vê o próprio boletim | ✅ 200 |
| 22 | Aluno não vê boletim de outro aluno | ✅ 403 |
| 23 | Professor vê boletim de aluno | ✅ 200 |

## Bug encontrado e corrigido durante os testes

O teste de subida do projeto (`manage.py check`) encontrou um erro:
a constante de status estava escrita `sTATUS_CHOICE` nos três
`models.py`, enquanto os campos usam `STATUS_CHOICE`. Corrigido no
commit de fix que acompanha este relatório. Depois da correção:
`System check identified no issues`.

## Fotos da aplicação rodando

Guia da API (`GET /api/`):

![Guia da API](imagens/01-guia-api.png)

Disciplinas com vagas e professor responsável (`GET /api/disciplinas/`):

![Disciplinas](imagens/02-disciplinas.png)

Boletim do aluno com média ponderada 9,2 (`GET /api/boletim/6/`):

![Boletim](imagens/03-boletim.png)

Inscrições (`GET /api/inscricoes/`):

![Inscrições](imagens/04-inscricoes.png)

Notas lançadas por inscrição e avaliação (`GET /api/notas/`):

![Notas](imagens/05-notas.png)

> A documentação Swagger (`/api/docs/`) não pôde ser fotografada no
> ambiente de teste porque ele bloqueia o CDN que carrega a
> interface; o endpoint do schema (`/api/schema/`) respondeu 200 com
> todos os endpoints novos (`inscricoes`, `avaliacoes`). Em um
> computador com internet normal, o Swagger abre normalmente.

## Como rodar

```bash
python -m venv venv
venv/bin/pip install -r requirements.txt
venv/bin/python manage.py migrate
venv/bin/python manage.py runserver
```

Depois abra `http://127.0.0.1:8000/api/` (guia) e
`http://127.0.0.1:8000/api/docs/` (Swagger).
