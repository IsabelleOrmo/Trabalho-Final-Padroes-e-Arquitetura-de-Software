"""Padrão State: cada estado da reserva decide quais transições aceita."""

from __future__ import annotations

from typing import TYPE_CHECKING

from reservas.domain.errors import TransicaoInvalidaError

if TYPE_CHECKING:
    from reservas.domain.reserva import Reserva


class EstadoReserva:
    nome: str
    ocupa_sala: bool = False
    aguarda_vaga: bool = False

    def confirmar(self, reserva: Reserva) -> None:
        raise TransicaoInvalidaError(self._mensagem("confirmar"))

    def cancelar(self, reserva: Reserva) -> None:
        raise TransicaoInvalidaError(self._mensagem("cancelar"))

    def _mensagem(self, acao: str) -> str:
        return f"Não é possível {acao} uma reserva no estado {self.nome}."


class EmEspera(EstadoReserva):
    nome = "EM_ESPERA"
    aguarda_vaga = True

    def confirmar(self, reserva: Reserva) -> None:
        reserva.definir_estado(Confirmada())

    def cancelar(self, reserva: Reserva) -> None:
        reserva.definir_estado(Cancelada())


class Confirmada(EstadoReserva):
    nome = "CONFIRMADA"
    ocupa_sala = True

    def cancelar(self, reserva: Reserva) -> None:
        reserva.definir_estado(Cancelada())


class Cancelada(EstadoReserva):
    nome = "CANCELADA"
