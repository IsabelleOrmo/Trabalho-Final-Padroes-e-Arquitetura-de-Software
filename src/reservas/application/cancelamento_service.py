from dataclasses import dataclass
from decimal import Decimal

from reservas.application.ports import (
    PublicadorDeEventos,
    Relogio,
    RepositorioReservas,
)
from reservas.domain.errors import ReservaNaoEncontradaError
from reservas.domain.eventos import VagaLiberada
from reservas.domain.politicas import SEM_MULTA, PoliticaCancelamento
from reservas.domain.reserva import Reserva


@dataclass(frozen=True)
class ResultadoCancelamento:
    reserva: Reserva
    multa: Decimal


class CancelamentoService:
    """Caso de uso: cancelar uma reserva, cobrar multa e liberar a vaga."""

    def __init__(
        self,
        reservas: RepositorioReservas,
        politica: PoliticaCancelamento,
        publicador: PublicadorDeEventos,
        relogio: Relogio,
    ) -> None:
        self._reservas = reservas
        self._politica = politica
        self._publicador = publicador
        self._relogio = relogio

    def cancelar(self, reserva_id: int) -> ResultadoCancelamento:
        reserva = self._obter(reserva_id)
        multa = self._multa(reserva)
        self._cancelar(reserva)
        return ResultadoCancelamento(reserva, multa)

    def desfazer_criacao(self, reserva_id: int) -> None:
        """Cancela sem multa: usado quando o próprio usuário desfaz a reserva."""
        self._cancelar(self._obter(reserva_id))

    def _multa(self, reserva: Reserva) -> Decimal:
        if not reserva.ocupa_sala:
            return SEM_MULTA
        return self._politica.multa(reserva, self._relogio.agora())

    def _cancelar(self, reserva: Reserva) -> None:
        with self._reservas.bloquear_sala(reserva.sala_id):
            libera_vaga = reserva.ocupa_sala
            reserva.cancelar()
            self._reservas.salvar(reserva)
        if libera_vaga:
            evento = VagaLiberada(reserva.id, reserva.sala_id, reserva.periodo)
            self._publicador.publicar(evento)

    def _obter(self, reserva_id: int) -> Reserva:
        reserva = self._reservas.obter(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(reserva_id)
        return reserva
