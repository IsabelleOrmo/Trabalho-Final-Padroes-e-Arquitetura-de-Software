# Sistema de Gerenciamento de Reservas

Projeto final da disciplina de Padrões e Arquitetura de Software — PUC-Campinas.

## Integrantes

| Nome | RA |
| --- | --- |
| Beatriz Oliveira Martins | 24018492 |
| Davi Andrade Macedo | 24011150 |
| Isabelle Ormo Crenonini | 24007567 |
| Guilherme Guedes Teixeira | 24021514 |

## O que é o sistema?

O sistema consiste em uma API desenvolvida em Python para o gerenciamento de reservas de salas e laboratórios.

Seu objetivo é automatizar o processo de gerenciamento dos espaços, permitindo a realização e o cancelamento de reservas, o controle de conflitos de horários e a notificação de usuários sobre a disponibilidade de vagas liberadas.

O projeto aplica princípios SOLID, práticas de Clean Code, padrões de projeto GoF e decisões arquiteturais documentadas por meio de ADRs (Architecture Decision Records).

## Tecnologias utilizadas

- Python 3.12
- FastAPI
- Uvicorn
- Pytest
- Ruff
- GitHub Actions
- Mermaid

## Como instalar e rodar?

### 1. Pré-requisitos

- Python 3.12
- Git
- Pip

### 2. Clonar o repositório

```bash
git clone https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software.git
cd Trabalho-Final-Padroes-e-Arquitetura-de-Software
```

### 3. Criar um ambiente virtual

```bash
python -m venv .venv
```

No Windows (PowerShell):

```powershell
.\.venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
source .venv/bin/activate
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Executar os testes

```bash
pytest
```

Os testes verificam as regras de negócio implementadas, incluindo:

- Validação dos períodos de reserva.
- Identificação de conflitos de horários.
- Transições entre os estados de uma reserva.
- Políticas de cancelamento.
- Prioridade dos usuários.

A configuração do pytest está disponível no arquivo [pyproject.toml](pyproject.toml).

### 6. Verificar a qualidade do código

Para verificar possíveis problemas no código:

```bash
ruff check .
```

Para aplicar a formatação padronizada:

```bash
ruff format .
```

Para verificar a formatação sem modificar os arquivos:

```bash
ruff format --check .
```

Essas verificações também são executadas automaticamente pelo GitHub Actions nos pull requests e nas alterações incorporadas à branch main.

## Estrutura do projeto

- `src/reservas/`: código-fonte do sistema.
- `src/reservas/domain/`: entidades, regras de negócio, estados e políticas.
- `src/tests/`: testes automatizados.
- `docs/`: documentação técnica e arquitetural.
- `adrs/`: registros das decisões arquiteturais.
- `diagrams/`: arquivos-fonte dos diagramas.
- `.github/`: configurações de integração contínua e template de pull request.
- `pyproject.toml`: configurações do Ruff e do pytest.
- `requirements.txt`: dependências do projeto.

## Mapa da documentação

| Documento | Descrição |
| --- | --- |
| [1. Contexto](docs/1-contexto.md) | Problema, público-alvo e escopo do sistema. |
| [2. Qualidade](docs/2-qualidade.md) | Atributos de qualidade, critérios de avaliação e trade-offs. |
| [3. Arquitetura](docs/3-arquitetura.md) | Estilo arquitetural, organização interna e diagramas. |
| [4. SOLID](docs/4-solid.md) | Aplicação dos princípios SOLID no projeto. |
| [5. Clean Code](docs/5-clean-code.md) | Práticas de código limpo, padronização e testes. |
| [6. Padrões GoF](docs/6-gof.md) | Padrões de projeto, justificativas, benefícios e custos. |
| [7. Padrão transversal](docs/7-transversal.md) | Aplicação de uma preocupação transversal de arquitetura. |
| [8. Conclusão](docs/8-conclusao.md) | Resultados, dificuldades, aprendizados e referências. |

## Decisões arquiteturais (ADRs)

As decisões arquiteturais são registradas individualmente, apresentando seu contexto, alternativas, justificativas e consequências.

| ADR | Decisão |
| --- | --- |
| [ADR 0001](adrs/0001-estrutura-geral.md) | Estrutura geral do sistema. |
| [ADR 0002](adrs/0002-dados.md) | Organização e armazenamento dos dados. |
| [ADR 0003](adrs/0003-organizacao-interna.md) | Organização interna do sistema. |
| [ADR 0004](adrs/0004-implantacao.md) | Estratégia de implantação. |
| [ADR 0005](adrs/0005-periodos.md) | Validação e representação dos períodos de reserva. |

## Diagramas

Os arquivos-fonte dos diagramas arquiteturais estão disponíveis na pasta [diagrams](diagrams/).

- [C4 — Contexto](diagrams/c4-contexto.mmd)
- [C4 — Contêineres](diagrams/c4-conteineres.mmd)
- [C4 — Componentes](diagrams/c4-componentes.mmd)

## Integração contínua

O projeto utiliza GitHub Actions para automatizar as verificações de qualidade do código.

O pipeline executa:

1. Instalação das dependências.
2. Verificação do código com Ruff.
3. Verificação da formatação.
4. Execução dos testes automatizados com Pytest.

A configuração do pipeline está disponível em [ci.yml](.github/workflows/ci.yml).

O desenvolvimento é organizado por branches e pull requests, permitindo a revisão das alterações pelos integrantes antes da integração à branch principal.
