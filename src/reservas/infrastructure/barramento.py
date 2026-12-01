from reservas.application.ports import Observador
from reservas.domain.eventos import Evento


class BarramentoDeEventos:
    """Assunto (Subject) do padrão Observer: entrega cada evento aos inscritos."""

    def __init__(self) -> None:
        self._observadores: list[Observador] = []

    def inscrever(self, observador: Observador) -> None:
        self._observadores.append(observador)

    def publicar(self, evento: Evento) -> None:
        for observador in list(self._observadores):
            observador.atualizar(evento)
