# SOLID no SalaCerta

Os exemplos abaixo foram retirados do código atual deste projeto. Cada seção mostra o trecho e o efeito concreto na implementação.

## S — Responsabilidade única (SRP)

**Onde aparece:** `src/reservas/application/cancelamento_service.py`, método `_cancelar` (linha 51), e `src/reservas/application/promotor_da_fila.py`, método `atualizar`.

```python
# CancelamentoService
def _cancelar(self, reserva: Reserva) -> None:
    with self._reservas.bloquear_sala(reserva.sala_id):
        libera_vaga = reserva.ocupa_sala
        reserva.cancelar()
        self._reservas.salvar(reserva)
    if libera_vaga:
        evento = VagaLiberada(reserva.id, reserva.sala_id, reserva.periodo)
        self._publicador.publicar(evento)
```

```python
# PromotorDaFila
def atualizar(self, evento: Evento) -> None:
    if not isinstance(evento, VagaLiberada):
        return
    for promovida in self._promover(evento.sala_id):
        self._publicador.publicar(ReservaConfirmada.de(promovida))
```

**Efeito no código:** o serviço cancela e informa que surgiu uma vaga. A escolha de quem será promovido fica no `PromotorDaFila`, que ordena os candidatos por prioridade e verifica os horários disponíveis. Alterar essa escolha não exige alterar o serviço de cancelamento. Isso evita concentrar cancelamento, ordenação da fila e promoção no mesmo serviço.

**Evidência existente:** `tests/test_fluxos.py::test_cancelar_promove_primeiro_da_fila_por_prioridade` verifica que o aluno é promovido antes da visitante, mesmo tendo chegado depois.

## O — Aberto/fechado (OCP)

**Onde aparece:** `src/reservas/domain/politicas.py` (a partir da linha 17) e `src/reservas/application/cancelamento_service.py`, método `_multa` (linha 46).

```python
class PoliticaCancelamento(Protocol):
    def multa(self, reserva: Reserva, agora: datetime) -> Decimal: ...


class CancelamentoGratuito:
    def multa(self, reserva: Reserva, agora: datetime) -> Decimal:
        return SEM_MULTA


class CancelamentoComAntecedencia:
    """Cobra multa fixa se o cancelamento vier perto demais do início."""

    def __init__(self, antecedencia: timedelta, valor: Decimal) -> None:
        self._antecedencia = antecedencia
        self._valor = valor

    def multa(self, reserva: Reserva, agora: datetime) -> Decimal:
        if reserva.periodo.inicio - agora >= self._antecedencia:
            return SEM_MULTA
        return self._valor
```

```python
# CancelamentoService
def _multa(self, reserva: Reserva) -> Decimal:
    if not reserva.ocupa_sala:
        return SEM_MULTA
    return self._politica.multa(reserva, self._relogio.agora())
```

**Efeito no código:** o serviço não contém uma sequência de condições para identificar cada tipo de cobrança. As duas regras já existentes ficam em classes próprias. Uma nova regra pode implementar `multa` e ser fornecida na montagem do serviço, sem editar seu fluxo de cancelamento. Isso evita acumular regras de cobrança dentro do caso de uso. A regra de não cobrar reservas em espera continua explicitamente no serviço.

**Evidência existente:** `tests/test_dominio.py::test_multa_so_quando_cancela_perto_do_inicio` e `test_cancelamento_gratuito_nunca_cobra` exercitam as duas políticas.

## L — Substituição de Liskov (LSP)

**Onde aparece:** `src/reservas/application/ports.py`, contrato `Relogio` (linha 42); `src/reservas/infrastructure/relogio.py`; e `tests/test_fluxos.py`, classe `RelogioFixo` (linha 22).

```python
# application/ports.py
class Relogio(Protocol):
    def agora(self) -> datetime: ...
```

```python
# infrastructure/relogio.py
class RelogioDoSistema:
    def agora(self) -> datetime:
        return datetime.now(UTC)
```

```python
# tests/test_fluxos.py
class RelogioFixo:
    def __init__(self, agora: datetime) -> None:
        self._agora = agora

    def agora(self) -> datetime:
        return self._agora


def test_cancelar_perto_do_inicio_cobra_multa():
    sistema = montar_sistema(RelogioFixo(datetime(2026, 12, 1, 8, tzinfo=UTC)))
    reserva = sistema.reservas.reservar(pedido(ANA))

    resultado = sistema.cancelamentos.cancelar(reserva.id)

    assert resultado.multa == Decimal("10.00")
```

**Efeito no código:** o relógio real é substituído pelo relógio fixo e o mesmo fluxo de cancelamento continua funcionando, sem tratamento especial para testes. Ambos entregam um `datetime` com fuso nos usos mostrados. A substituição permite verificar a multa de R$ 10,00 com um horário controlado, evitando que o resultado dependa do dia e da hora em que o teste for executado. As classes atendem ao `Protocol` pela sua estrutura, sem precisar herdar dele.

**Evidência existente:** além do teste acima, `tests/test_fluxos.py::test_cancelar_longe_do_inicio_nao_cobra_multa` usa o relógio fixo da fixture para verificar o cenário sem multa.

## I — Segregação de interfaces (ISP)

**Onde aparece:** `src/reservas/application/ports.py` (linhas 34 e 38) e `src/reservas/infrastructure/barramento.py`.

```python
# application/ports.py
class Observador(Protocol):
    def atualizar(self, evento: Evento) -> None: ...


class PublicadorDeEventos(Protocol):
    def publicar(self, evento: Evento) -> None: ...
```

```python
# infrastructure/barramento.py
class BarramentoDeEventos:
    """Assunto (Subject) do padrão Observer: entrega cada evento aos inscritos."""

    def __init__(self) -> None:
        self._observadores: list[Observador] = []

    def inscrever(self, observador: Observador) -> None:
        self._observadores.append(observador)

    def publicar(self, evento: Evento) -> None:
        for observador in list(self._observadores):
            observador.atualizar(evento)
```

**Efeito no código:** `ReservaService` e `CancelamentoService` recebem `PublicadorDeEventos` e só precisam de `publicar`; não dependem de `inscrever` nem da lista interna de observadores. Já o `RegistradorDeEventos` precisa implementar apenas `atualizar`, sem métodos vazios de publicação ou inscrição. Isso evita impor operações sem utilidade a quem só recebe eventos e reduz o contrato exigido pelos serviços.

**Uso concreto:** em `src/reservas/composicao.py`, o barramento recebe o registrador e o promotor como observadores e é passado aos serviços como publicador.

## D — Inversão de dependência (DIP)

**Onde aparece:** `src/reservas/application/reserva_service.py`, construtor de `ReservaService`, e `src/reservas/composicao.py`, função `montar_sistema` (linha 39).

```python
# application/reserva_service.py
def __init__(
    self,
    salas: RepositorioSalas,
    usuarios: RepositorioUsuarios,
    reservas: RepositorioReservas,
    publicador: PublicadorDeEventos,
) -> None:
    self._salas = salas
    self._usuarios = usuarios
    self._reservas = reservas
    self._publicador = publicador
```

```python
# composicao.py — trechos de montar_sistema
repositorio = RepositorioReservasMemoria()
barramento = BarramentoDeEventos()
```

```python
# composicao.py — argumento reservas da construção de Sistema
reservas=ReservaService(
    RepositorioSalasMemoria(SALAS_DEMO),
    RepositorioUsuariosMemoria(USUARIOS_DEMO),
    repositorio,
    barramento,
),
```

**Efeito no código:** `ReservaService` depende dos contratos declarados na aplicação e não importa os repositórios em memória nem o barramento concreto. A escolha das implementações acontece na composição. Assim, uma futura persistência em banco pode ser conectada preservando o caso de uso, desde que cumpra todo o contrato de `RepositorioReservas`, inclusive o bloqueio por sala. Isso evita misturar a regra de reservar com detalhes de armazenamento e sincronização. A versão disponível implementa apenas a persistência em memória; não há adaptador de banco para demonstrar essa troca hoje.

## Histórico e verificação

Esta cópia não contém diretório `.git` nem referência a PR de refatoração. Por isso, os exemplos mostram a implementação atual, sem atribuir mudanças a um histórico não disponível.

Os testes citados existem no projeto. A tentativa de executar `python -m pytest -q` neste ambiente não chegou a rodá-los, pois o módulo `pytest` não está instalado.
