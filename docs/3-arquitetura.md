#[text](../../../../../Downloads/3-arquitetura.markdown) Arquitetura


## Visão geral e premissas

O SalaCerta é um sistema de reserva de salas com fila de espera, escrito em Python 3.12 e FastAPI (cerca de 1.180 linhas), que roda em um único processo e guarda tudo em memória.

O usuário reserva uma sala, entra na fila se o horário está ocupado, cancela (com multa conforme a antecedência) e pode desfazer a última ação. Quando uma reserva confirmada é cancelada, a vaga vai para quem espera, na ordem professor, aluno, visitante.

- **Fontes:** o código do zip (`reservas/src/reservas`, `tests`, `pyproject.toml`) e o livro *Estilos Arquiteturais de Software: guia de consulta* (Abreu), capítulos 3, 5, 6, 7 e 9 e Apêndice B.4. Os termos "Quando adotar", "Quando evitar" e "Custo real" são as seções 5.5 a 5.7, 6.5 a 6.7 e 9.5 a 9.7.
- **Limites do código atual:** não há banco de dados, autenticação nem processo externo; salas e usuários são dados de demonstração em `composicao.py`; o histórico de desfazer é global e some ao reiniciar.
- **Convenção de conectores:** as setas levam o tipo do conector como rótulo: chamada, evento ou fluxo (capítulo 3, Tabela 3.1).

## Plano macro: monolito em camadas

O SalaCerta é um monolito em camadas (capítulo 5): uma unidade de implantação, um processo e uma chamada de função como conector, o que permite garantir com uma trava local a regra mais importante, "uma sala não tem duas reservas confirmadas no mesmo período". As camadas são a apresentação (`api/`), o negócio (`application/` e `domain/`) e a persistência (`infrastructure/memoria.py`).

**Quando adotar (seção 5.5)**

- Equipe única no mesmo repositório, sem implantação independente por grupo: vale, o sistema todo cabe em um pacote.
- Domínio pequeno: vale, há só sala, usuário, reserva, fila e duas políticas.
- Regras concentradas: vale, ficam em `domain/` (conflito de período, estados, multa, prioridade).
- Carga atendida por cópias do mesmo processo atrás de um balanceador: não vale hoje, porque o estado em memória impede ter duas cópias.

**Quando evitar (seção 5.6)**

- Escala organizacional, com várias equipes liberando em ritmos diferentes: não há.
- Partes com perfis de carga muito distintos: não há; todas as rotas são leves e parecidas.
- Domínio grande e rico, em que a camada de negócio vira um bloco sem fronteiras: não é o caso, e o domínio já está separado em arquivos pequenos.
- O erro mais comum do estilo, não verificar a regra de dependência, **ocorre aqui**: o `pyproject.toml` configura o ruff, mas nada checa as importações entre camadas. Hoje a regra é respeitada (o domínio só importa a biblioteca padrão e a si mesmo), mas por disciplina, não por verificação.

**Custo real (seção 5.7)**

| Dimensão | Custo segundo o livro | No SalaCerta |
| --- | --- | --- |
| Operação | baixo | um processo (uvicorn), nada mais a operar |
| Time | baixo no início, crescente | um time, um repositório |
| Dados | baixo: esquema único, transação local | sem banco; a exclusão mútua é uma trava por sala; o estado se perde ao reiniciar |
| Teste | médio | rápido, porque tudo roda em memória (`test_dominio`, `test_fluxos`, `test_api`) |
| Governança | médio: sem função de aptidão a fronteira apodrece | ponto fraco: falta um verificador de importações no pipeline |
| Desempenho | baixo a médio | cada requisição atravessa API, comandos, serviço e repositório; o código não traz medição |

O próximo passo de menor custo é transformar a regra de dependência em teste de integração com um verificador como o import-linter, que o livro cita nos capítulos 5 e 6.

## Plano interno: hexagonal (portas e adaptadores)

Dentro do monolito, o código segue a arquitetura hexagonal (capítulo 7): o núcleo (`domain/` mais os casos de uso) declara as portas, os adaptadores as implementam, e a dependência de código aponta para dentro. Clean e Onion são variantes da mesma ideia (seção 7.2.1); o código usa o vocabulário hexagonal (`ports.py`, adaptadores, `composicao.py`).

```mermaid
flowchart LR
  subgraph ENT["Adaptador primário · api/"]
    API["app.py<br/>rotas FastAPI"]
  end
  subgraph APP["Casos de uso e portas · application/"]
    CMD["comandos.py<br/>Command e histórico"]
    RS["reserva_service.py"]
    CS["cancelamento_service.py"]
    PF["promotor_da_fila.py"]
    PORTS{{"ports.py<br/>portas secundárias"}}
  end
  subgraph DOM["Núcleo · domain/"]
    D["reserva, estados, periodo, politicas,<br/>agenda, eventos, errors"]
  end
  subgraph SAI["Adaptadores secundários · infrastructure/"]
    MEM["memoria.py<br/>repositórios e trava por sala"]
    BUS["barramento.py<br/>Observer em processo"]
    OBS["observabilidade.py<br/>logs JSON"]
    REL["relogio.py"]
  end
  COMP["composicao.py<br/>ponto único de montagem"]
  API -->|"chamada"| CMD
  CMD -->|"chamada"| RS
  CMD -->|"chamada"| CS
  RS & CS & PF --> PORTS
  RS & CS & PF --> D
  MEM & BUS & OBS & REL -.->|"implementa"| PORTS
  COMP -.->|"monta e injeta"| API
```

Setas cheias são dependências de código ou chamadas; as tracejadas, implementação de porta e montagem. O núcleo não aponta para ninguém fora dele.

| Parte | Pasta / arquivo (`reservas/src/reservas/`) | O que contém |
| --- | --- | --- |
| Núcleo (domínio) | `domain/` | `reserva.py` e `estados.py` (State), `periodo.py`, `politicas.py` (Strategy de multa e prioridade), `agenda.py`, `eventos.py`, `models.py`, `errors.py` |
| Casos de uso | `application/reserva_service.py`, `cancelamento_service.py`, `promotor_da_fila.py`, `comandos.py` | Reservar ou enfileirar, cancelar com multa, promover a fila, desfazer (Command) |
| Portas secundárias | `application/ports.py` | `RepositorioSalas`, `RepositorioUsuarios`, `RepositorioReservas`, `PublicadorDeEventos`, `Observador`, `Relogio` |
| Adaptador primário | `api/app.py` | Rotas FastAPI, tradução de erro de domínio em HTTP, log de requisição |
| Adaptadores secundários | `infrastructure/memoria.py`, `barramento.py`, `observabilidade.py`, `relogio.py` | Repositórios em memória com trava por sala, barramento de eventos (Observer), logs JSON, relógio |
| Montagem | `composicao.py` | Único ponto que conhece as implementações concretas e as liga |
| Testes | `tests/` | `test_dominio.py`, `test_fluxos.py`, `test_api.py` |

Por que o estilo se aplica (seções 7.5 a 7.7): os adaptadores em memória permitem demonstrar a regra de negócio sem decidir ainda o banco, o domínio tem invariantes reais (conflito de período, transições de estado) e o erro mais comum, uma pasta `domain/` que importa framework, não ocorre. O custo está na cerimônia: são seis portas, acima das duas a quatro que Cockburn relata como naturais, e trocar a memória por um banco exigirá mapeamento escrito à mão no adaptador. Dois desvios pequenos: `api/app.py` monta o `Periodo` (objeto de domínio) e `Sistema` expõe o repositório concreto para a rota `/health`.

## Dois estilos considerados e descartados

Foram descartados o monolito modular e os microsserviços, porque o primeiro pede fronteiras de negócio que o sistema ainda não tem e o segundo cobra uma plataforma e uma consistência distribuída que o problema não exige.

| Estilo descartado | O que seria aqui | Motivo do descarte |
| --- | --- | --- |
| Monolito modular (capítulo 6) | Módulos por capacidade de negócio, cada um com `api.py` público e interno privado, fronteira vigiada por verificador | O livro corta o estilo por capacidade de negócio, e o SalaCerta tem uma só (reservas), então haveria um módulo único. Não há domínio grande nem intenção de extrair serviços (seção 6.5). Sem função de aptidão a fronteira é ficção e o excesso de cerimônia não traz benefício (seção 6.6). Vira opção quando surgir uma segunda capacidade, como a cobrança das multas. |
| Microsserviços (capítulo 9) | Serviços separados de reservas, fila e cancelamento, cada um com seu dado | Nenhum sinal da seção 9.5 aparece: não há vários times, escala heterogênea nem plataforma de implantação. A seção 9.6 desaconselha time pequeno, sistema que cabe na cabeça de uma pessoa e consistência forte, que aqui é o `with bloquear_sala(...)` e viraria saga. Dividir por reserva, fila e cancelamento seria o eixo errado e geraria um monolito distribuído. |

O que a arquitetura orientada a eventos traria (desacoplar o cancelamento da promoção) já existe no `BarramentoDeEventos` em processo. O livro (seção 6.9) lembra que trocar esse barramento por um tópico externo exige idempotência e padrão outbox.

## C4 nível 1: contexto

O SalaCerta tem um único tipo de ator, o usuário, e uma única saída externa, a saída padrão onde escreve os logs JSON. Nos níveis 1 e 2 o rótulo da seta traz a ação e, entre colchetes, o tipo de conector, como pede a convenção do livro (seção 3.6 e modelos do Apêndice B.4).

```mermaid
C4Context
  title Nível 1 (contexto) do SalaCerta
  Person(usuario, "Usuário", "Professor, aluno ou visitante que reserva e cancela salas")
  System(sala, "SalaCerta", "Reserva salas, mantém fila de espera e cobra multa de cancelamento")
  System_Ext(logs, "Saída padrão", "Recebe os logs JSON de requisições e eventos")
  Rel(usuario, sala, "Reserva, cancela e desfaz", "chamada (HTTP/JSON)")
  Rel(sala, logs, "Escreve logs", "fluxo (JSON)")
  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

O perfil do usuário (professor, aluno, visitante) só muda a prioridade na fila; todos usam a mesma interface HTTP.

## C4 nível 2: contêineres

Há um único contêiner, a aplicação Python. O estado em memória não aparece como contêiner de dados porque não se implanta separado: vive dentro do mesmo processo.

```mermaid
C4Container
  title Nível 2 (contêineres) do SalaCerta
  Person(usuario, "Usuário", "Professor, aluno ou visitante")
  System_Ext(logs, "Saída padrão", "Recebe os logs JSON")
  System_Boundary(sala, "SalaCerta") {
    Container(app, "Aplicação SalaCerta", "Python 3.12, FastAPI, uvicorn", "Único processo: API, regras de reserva, fila de espera, eventos e estado em memória")
  }
  Rel(usuario, app, "Reserva, cancela e desfaz", "chamada (HTTP/JSON)")
  Rel(app, logs, "Escreve logs", "fluxo (JSON)")
  UpdateLayoutConfig($c4ShapeInRow="3", $c4BoundaryInRow="1")
```

Se o estado passar a um banco, ele vira um segundo contêiner e o sistema deixa de depender de uma única cópia do processo.

## C4 nível 3: componentes

O nível 3 abre a aplicação. Como no modelo B.4.3 do livro, é um diagrama de fluxo: caixa é componente, cilindro é armazenamento, o tracejado é a unidade de implantação e cada seta traz o tipo do conector. O cancelamento publica `VagaLiberada` e o promotor da fila reage, sem que um conheça o outro.

```mermaid
flowchart TB
  cliente["Usuário (cliente HTTP)"]
  subgraph alvo["Aplicação SalaCerta (unidade de implantação)"]
    api["API HTTP<br/>traduz requisição e erro de domínio"]
    cmd["Comandos e histórico<br/>executa e desfaz ações"]
    rs["ReservaService<br/>reserva ou enfileira"]
    cs["CancelamentoService<br/>cancela, calcula multa, libera vaga"]
    pf["PromotorDaFila<br/>confirma quem espera"]
    dom["Domínio<br/>reserva, estados, período, políticas"]
    bus["BarramentoDeEventos<br/>entrega eventos em processo"]
    reg["RegistradorDeEventos<br/>escreve cada evento como log"]
    repo[("Repositórios em memória<br/>reservas, salas, usuários")]
  end
  saida["Saída padrão"]
  cliente -->|"chamada (HTTP)"| api
  api -->|"chamada"| cmd
  cmd -->|"chamada"| rs
  cmd -->|"chamada"| cs
  rs & cs & pf -->|"chamada"| dom
  rs & cs & pf -->|"acesso a dado"| repo
  rs & cs -->|"evento"| bus
  bus -->|"evento: VagaLiberada"| pf
  pf -->|"evento: ReservaConfirmada"| bus
  bus -->|"evento"| reg
  reg -->|"fluxo (JSON)"| saida
  style alvo fill:#ffffff,stroke:#444444,stroke-dasharray: 6 4
```

Saíram do desenho, para respeitar o limite de doze elementos, os tipos de erro de domínio e a raiz de composição (`composicao.py`), que só monta as peças.

## Diagrama de sequência: cancelar e promover a fila

O fluxo central é cancelar uma reserva confirmada: o sistema calcula a multa, libera a vaga e promove, na mesma requisição, quem estava esperando.

```mermaid
sequenceDiagram
  autonumber
  actor U as Usuário
  participant API as API HTTP
  participant H as Histórico + ComandoCancelar
  participant CS as CancelamentoService
  participant R as Repositório (memória)
  participant P as Política de multa
  participant B as BarramentoDeEventos
  participant L as RegistradorDeEventos
  participant F as PromotorDaFila
  U->>API: chamada: DELETE /reservas/{id}
  API->>H: chamada: executar(comando)
  H->>CS: chamada: cancelar(id)
  CS->>R: chamada: obter(id)
  R-->>CS: reserva CONFIRMADA
  CS->>P: chamada: multa(reserva, agora)
  P-->>CS: multa (0,00 ou 10,00)
  rect rgb(240, 240, 240)
    Note over CS,R: trava da sala
    CS->>R: chamada: reserva.cancelar() e salvar()
  end
  CS->>B: evento: VagaLiberada
  B->>L: evento: VagaLiberada
  L-->>B: fluxo: log JSON na saída padrão
  B->>F: evento: VagaLiberada
  rect rgb(240, 240, 240)
    Note over F,R: trava da sala
    F->>R: chamada: fila_da_sala() e confirmadas_da_sala()
    F->>R: chamada: confirmar() e salvar() de quem cabe, por prioridade
  end
  F->>B: evento: ReservaConfirmada (um por promovida)
  B->>L: evento: ReservaConfirmada
  CS-->>H: resultado (reserva, multa)
  H-->>API: comando guardado no histórico
  API-->>U: 200 {reserva_id, multa}
```

O desenho mostra três pontos: a multa só é calculada se a reserva ocupava a sala; o evento é publicado depois de soltar a trava, e o promotor toma a trava de novo para confirmar a fila (professor, aluno, visitante); e tudo acontece na mesma requisição, porque o barramento entrega de forma síncrona.
