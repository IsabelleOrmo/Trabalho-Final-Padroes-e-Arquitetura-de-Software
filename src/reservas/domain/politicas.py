"""Padrão Strategy: regras de cancelamento e de prioridade que variam."""

from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Protocol

from reservas.domain.models import Perfil

if TYPE_CHECKING:
    from reservas.domain.reserva import Reserva

SEM_MULTA = Decimal("0.00")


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


class PoliticaPrioridade(Protocol):
    def nivel(self, perfil: Perfil) -> int:
        """Menor número = atendido primeiro na fila."""
        ...


class PrioridadePorPerfil:
    _NIVEIS = {Perfil.PROFESSOR: 0, Perfil.ALUNO: 1, Perfil.VISITANTE: 2}

    def nivel(self, perfil: Perfil) -> int:
        return self._NIVEIS[perfil]
