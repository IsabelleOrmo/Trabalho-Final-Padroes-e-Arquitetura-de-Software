from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, Self

from reservas.domain.periodo import Periodo

if TYPE_CHECKING:
    from reservas.domain.reserva import Reserva


@dataclass(frozen=True)
class _EventoDeReserva:
    reserva_id: int
    sala_id: int
    usuario_id: int

    @classmethod
    def de(cls, reserva: Reserva) -> Self:
        return cls(reserva.id, reserva.sala_id, reserva.usuario_id)


class ReservaConfirmada(_EventoDeReserva):
    """A reserva passou a ocupar a sala."""


class ReservaEmEspera(_EventoDeReserva):
    """A sala estava ocupada; a reserva entrou na fila."""


@dataclass(frozen=True)
class VagaLiberada:
    """Uma reserva confirmada foi cancelada e o período ficou livre."""

    reserva_id: int
    sala_id: int
    periodo: Periodo


Evento = ReservaConfirmada | ReservaEmEspera | VagaLiberada
