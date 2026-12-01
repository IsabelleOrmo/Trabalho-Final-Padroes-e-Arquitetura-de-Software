from reservas.application.ports import PublicadorDeEventos, RepositorioReservas
from reservas.domain.agenda import periodo_livre
from reservas.domain.eventos import Evento, ReservaConfirmada, VagaLiberada
from reservas.domain.politicas import PoliticaPrioridade
from reservas.domain.reserva import Reserva


class PromotorDaFila:
    """Observador: quando uma vaga é liberada, confirma quem estava esperando."""

    def __init__(
        self,
        reservas: RepositorioReservas,
        prioridade: PoliticaPrioridade,
        publicador: PublicadorDeEventos,
    ) -> None:
        self._reservas = reservas
        self._prioridade = prioridade
        self._publicador = publicador

    def atualizar(self, evento: Evento) -> None:
        if not isinstance(evento, VagaLiberada):
            return
        for promovida in self._promover(evento.sala_id):
            self._publicador.publicar(ReservaConfirmada.de(promovida))

    def _promover(self, sala_id: int) -> list[Reserva]:
        promovidas: list[Reserva] = []
        with self._reservas.bloquear_sala(sala_id):
            for candidata in self._fila_por_prioridade(sala_id):
                confirmadas = self._reservas.confirmadas_da_sala(sala_id)
                if periodo_livre(confirmadas, candidata.periodo):
                    candidata.confirmar()
                    self._reservas.salvar(candidata)
                    promovidas.append(candidata)
        return promovidas

    def _fila_por_prioridade(self, sala_id: int) -> list[Reserva]:
        fila = self._reservas.fila_da_sala(sala_id)
        return sorted(fila, key=lambda r: (self._prioridade.nivel(r.perfil), r.id))
