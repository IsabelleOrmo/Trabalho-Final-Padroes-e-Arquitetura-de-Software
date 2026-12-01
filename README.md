# SalaCerta

API para reserva de salas e laboratórios, desenvolvida como trabalho final da disciplina de Padrões e Arquitetura de Software.

## Integrantes

- Beatriz Oliveira Martins - 24018492
- Davi Andrade Macedo - 24011150
- Isabelle Ormo Crenonini - 24007567
- Guilherme Guedes Teixeira - 24021514

## O que é o sistema

O sistema é uma API em Python para gerenciamento de reservas de salas e laboratórios. Ele permite realizar e cancelar reservas e automatiza o aproveitamento das vagas liberadas:

- **Reserva com fila de espera:** se o horário pedido está livre, a reserva é confirmada. Se já está ocupado, a pessoa entra na fila de espera.
- **Vaga liberada:** quando uma reserva confirmada é cancelada, o sistema confirma automaticamente a próxima reserva da fila cujo horário ficou livre, respeitando a prioridade por perfil (professor, depois aluno, depois visitante).
- **Multa de cancelamento:** cancelamentos feitos perto do início da reserva geram multa, conforme a política configurada.
- **Desfazer:** uma reserva ou um cancelamento pode ser desfeito.
- **Observabilidade:** cada requisição e cada evento do sistema geram logs estruturados em JSON, e há um endpoint de health check.

## Tecnologias

- Python 3.12 ou superior
- FastAPI e Uvicorn
- pytest (testes) e ruff (linter e formatador)
- GitHub Actions (CI)

## Como instalar e rodar

### Pré-requisitos

- Python 3.12 ou superior (confira com `python --version`)
- Git

### 1. Clonar o repositório

```bash
git clone https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software.git
cd Trabalho-Final-Padroes-e-Arquitetura-de-Software
```

### 2. Criar o ambiente virtual e instalar as dependências

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Linux ou macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Subir a API

```bash
uvicorn reservas.api.app:app --app-dir src --reload
```

A API fica disponível em `http://127.0.0.1:8000`. Para parar, use `Ctrl+C`.

### 4. Usar a API

- **Documentação interativa:** abra `http://127.0.0.1:8000/docs`. Em cada endpoint, clique em *Try it out*, preencha o corpo e clique em *Execute*.
- **Health check:** `http://127.0.0.1:8000/health`.

| Método | Rota | O que faz |
|---|---|---|
| `POST` | `/reservas` | Cria uma reserva (confirmada ou em espera) |
| `DELETE` | `/reservas/{id}` | Cancela a reserva e devolve a multa |
| `POST` | `/reservas/desfazer` | Desfaz o último comando executado |
| `GET` | `/health` | Verifica se a API está no ar |

Exemplo de corpo para `POST /reservas` (o fuso horário é obrigatório):

```json
{
  "sala_id": 1,
  "usuario_id": 1,
  "inicio": "2026-12-01T10:00:00-03:00",
  "fim": "2026-12-01T12:00:00-03:00"
}
```

### Dados de demonstração

Salas e usuários são fixos e ficam em `src/reservas/composicao.py`. As reservas ficam apenas em memória e são perdidas ao reiniciar a API.

| Salas | | Usuários | |
|---|---|---|---|
| 1 | Laboratório 101 | 1 | Ana (professor) |
| 2 | Sala de Reuniões | 2 | Bruno (aluno) |
| | | 3 | Carla (visitante) |

### Roteiro rápido para ver o sistema funcionando

1. Crie uma reserva com `usuario_id` 1: o estado volta `CONFIRMADA`.
2. Crie outra no mesmo horário com `usuario_id` 3 e uma terceira com `usuario_id` 2: as duas voltam `EM_ESPERA`.
3. Cancele a reserva 1 com `DELETE /reservas/1`: a de Bruno (aluno) é confirmada antes da de Carla (visitante), mesmo tendo chegado depois. Os logs no terminal mostram os eventos.

### Testes e qualidade de código

Os mesmos comandos rodam automaticamente no GitHub Actions em todo pull request.

```bash
ruff check .          # linter
ruff format --check . # formatador
pytest                # testes automatizados
```

Para corrigir a formatação automaticamente, use `ruff format .`. A configuração do ruff e do pytest está em `pyproject.toml`.

## Estrutura do código

```text
src/reservas/
  domain/           regras de negócio (Periodo, Reserva, State, Strategy)
  application/      casos de uso, portas (interfaces), Observer e Command
  infrastructure/   adaptadores: repositório em memória, barramento de eventos, logs
  api/              adaptador de entrada HTTP (FastAPI)
  composicao.py     raiz de composição: liga as implementações às portas
tests/              testes automatizados
```

## Mapa da documentação

Toda a documentação fica neste repositório, em Markdown.

| Onde | O que contém |
|---|---|
| [`docs/1-contexto.md`](docs/1-contexto.md) | Problema, escopo e público do sistema |
| [`docs/2-qualidade.md`](docs/2-qualidade.md) | Atributos de qualidade e o trade-off assumido |
| [`docs/3-arquitetura.md`](docs/3-arquitetura.md) | Estilo arquitetural, organização interna, diagramas C4 e de sequência |
| [`docs/4-solid.md`](docs/4-solid.md) | Os cinco princípios SOLID, com trechos do código |
| [`docs/5-clean-code.md`](docs/5-clean-code.md) | Práticas de Clean Code, linter e testes |
| [`docs/6-gof.md`](docs/6-gof.md) | Padrões GoF aplicados, com problema, código, diagrama, benefício e custo |
| [`docs/7-transversal.md`](docs/7-transversal.md) | Padrão transversal: observabilidade |
| [`docs/8-conclusao.md`](docs/8-conclusao.md) | O que funcionou, o que não funcionou e referências |
| [`adrs/`](adrs/) | Registros de decisões de arquitetura (ADRs), ligados aos PRs |
| [`diagrams/`](diagrams/) | Fontes dos diagramas em Mermaid |
| [`.github/`](.github/) | Template de pull request e workflow do CI |

## Como trabalhamos no GitHub

- A `main` é protegida: toda mudança entra por pull request, revisado por outro integrante.
- Um ramo por mudança, com nome que diz o que é (`feat/...`, `fix/...`, `docs/...`, `refactor/...`).
- O CI (linter, formatador e testes) precisa passar antes do merge.
- Estratégia de merge única: squash merge.
- Commits no padrão Conventional Commits.
