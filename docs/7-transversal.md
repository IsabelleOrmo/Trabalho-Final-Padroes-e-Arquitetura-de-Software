# 7. Padrão Transversal: Observabilidade (Capítulo 18, seção 18.5)

Aplicamos **observabilidade** no SalaCerta: **logs estruturados em JSON** e um **health check**, com um **identificador de correlação** (`x-correlation-id`) e a **medição de latência** (`duracao_ms`) em cada requisição HTTP. Os eventos de domínio (reserva confirmada, em espera, vaga liberada) também viram logs estruturados.

Métricas agregadas e rastreamento distribuído ficaram fora do escopo.

---

## Por que este sistema precisa dele

- **Mudanças de estado sem requisição do usuário.** Quando uma reserva confirmada é cancelada, o `PromotorDaFila` (Observer) confirma automaticamente a próxima reserva da fila. Essa pessoa passa de `EM_ESPERA` para `CONFIRMADA` sem fazer nenhuma chamada. Sem log, ninguém consegue explicar por que ou quando isso aconteceu.
- **Disputa por horário.** Várias pessoas podem pedir a mesma sala ao mesmo tempo. Para investigar quem ficou com a vaga e quem entrou na fila, é preciso um registro ordenado e legível por máquina de cada decisão.
- **Cobrança de multa.** O cancelamento perto do início gera multa. A equipe precisa conseguir auditar a requisição que causou a cobrança.
- **Disponibilidade.** Um endpoint de health check permite verificar rapidamente se a API está no ar, sem depender de uma reserva de teste.

---

## Onde está no código

### 1. Logs estruturados em JSON

O `FormatadorJson` transforma cada registro de log em uma linha JSON, e `configurar_logs` o instala no logger raiz.

```python
class FormatadorJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        conteudo = {
            "nivel": record.levelname,
            "logger": record.name,
            "mensagem": record.getMessage(),
            **getattr(record, "campos", {}),
        }
        return json.dumps(conteudo, ensure_ascii=False, default=str)
```

Evidência: observabilidade.py — linhas 10 a 18

### 2. Eventos de domínio registrados como logs (Observer)

O `RegistradorDeEventos` é um observador inscrito no barramento de eventos. Cada evento publicado pelos casos de uso vira um log estruturado, sem que os casos de uso conheçam o logger.

```python
class RegistradorDeEventos:
    """Observador que registra cada evento de domínio como um log estruturado."""

    def __init__(self) -> None:
        self._log = logging.getLogger("reservas.eventos")

    def atualizar(self, evento: Evento) -> None:
        self._log.info(type(evento).__name__, extra={"campos": asdict(evento)})
```

Evidência: observabilidade.py — linhas 29 a 36

A inscrição do observador acontece na raiz de composição:

```python
barramento.inscrever(RegistradorDeEventos())
```

Evidência: composicao.py — linha 42
### 3. Middleware com `x-correlation-id` e `duracao_ms`

O middleware lê o `x-correlation-id` da requisição (ou gera um novo), mede o tempo de processamento, registra a requisição e devolve o identificador no cabeçalho da resposta.

```python
    @app.middleware("http")
    async def registrar_requisicao(request: Request, call_next):
        correlation_id = request.headers.get("x-correlation-id", str(uuid4()))
        inicio = time.perf_counter()
        resposta = await call_next(request)
        campos = {
            "correlation_id": correlation_id,
            "metodo": request.method,
            "rota": request.url.path,
            "status": resposta.status_code,
            "duracao_ms": round((time.perf_counter() - inicio) * 1000, 2),
        }
        log.info("requisicao", extra={"campos": campos})
        resposta.headers["x-correlation-id"] = correlation_id
        return resposta
```

Evidência: api/app.py — linhas 62 a 76

### 4. Health check

```python
    @app.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "reservas": sistema.repositorio.total()}
```

Evidência: api/app.py — linhas 112 a 114
### 5. Testes

Os testes de API verificam que o health check responde e que o cabeçalho `x-correlation-id` volta na resposta.

Evidência: tests/test_api.py — linhas 18 a 30

---

## Exemplo de saída

Ao criar uma reserva para a sala 1 (confirmada), pedir outra no mesmo horário (em espera) e cancelar a primeira, o terminal mostra, entre outras, estas linhas (formatadas aqui para leitura):

```json
{"nivel": "INFO", "logger": "reservas.eventos", "mensagem": "ReservaConfirmada", "reserva_id": 1, "sala_id": 1, "usuario_id": 1}
{"nivel": "INFO", "logger": "reservas.http", "mensagem": "requisicao", "correlation_id": "abc123", "metodo": "POST", "rota": "/reservas", "status": 201, "duracao_ms": 2.64}
{"nivel": "INFO", "logger": "reservas.eventos", "mensagem": "ReservaEmEspera", "reserva_id": 2, "sala_id": 1, "usuario_id": 2}
{"nivel": "INFO", "logger": "reservas.eventos", "mensagem": "VagaLiberada", "reserva_id": 1, "sala_id": 1, "periodo": {"inicio": "2026-12-01 10:00:00-03:00", "fim": "2026-12-01 12:00:00-03:00"}}
{"nivel": "INFO", "logger": "reservas.eventos", "mensagem": "ReservaConfirmada", "reserva_id": 2, "sala_id": 1, "usuario_id": 2}
{"nivel": "INFO", "logger": "reservas.http", "mensagem": "requisicao", "correlation_id": "78346e58-3ef0-4a28-86f5-3495c59b5b0e", "metodo": "DELETE", "rota": "/reservas/1", "status": 200, "duracao_ms": 1.1}
```

A sequência `VagaLiberada` seguida de `ReservaConfirmada` da reserva 2 mostra, no log, a promoção automática da fila.

---

## Benefícios e custos

### Benefícios

- Cada decisão do sistema (confirmar, enfileirar, liberar vaga, promover) fica registrada e pode ser consultada depois.
- O formato JSON pode ser lido e filtrado por ferramentas, sem depender de texto livre.
- `duracao_ms` dá uma medida observável do tempo de resposta de cada rota.
- O registro de eventos usa o padrão Observer: nenhum caso de uso foi alterado para ganhar logs.

### Limitações e custos

- **Eventos sem `correlation_id`.** O identificador só aparece nos logs HTTP. Os logs dos eventos de domínio não o carregam, então a ligação entre a requisição e a promoção da fila precisa ser feita por `reserva_id` e horário.
- **Health check superficial.** Ele confirma que a API responde e informa quantas reservas existem em memória. Como o repositório atual é em memória, não há dependência externa para verificar. Quando houver banco de dados, o endpoint deve validar a conexão.
- **Sem métricas agregadas.** Não há contadores nem histogramas (por exemplo, total de reservas por estado ou percentis de latência). Só dá para consultar valores individuais nos logs.
- **Configuração global.** `configurar_logs` substitui os handlers do logger raiz, o que afeta todas as bibliotecas que registram logs.
- **Custo de execução.** O middleware roda em todas as rotas e gera uma linha de log por requisição.


