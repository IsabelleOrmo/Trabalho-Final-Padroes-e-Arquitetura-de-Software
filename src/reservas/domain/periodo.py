from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from reservas.domain.errors import PeriodoInvalidoError


@dataclass(frozen=True)
class Periodo:
    """Intervalo de tempo [inicio, fim) com fuso horário."""

    inicio: datetime
    fim: datetime

    def __post_init__(self) -> None:
        if self.inicio.tzinfo is None or self.fim.tzinfo is None:
            raise PeriodoInvalidoError("Informe data e hora com fuso horário.")
        if self.fim <= self.inicio:
            raise PeriodoInvalidoError("O fim deve ser posterior ao início.")

    def conflita_com(self, outro: Periodo) -> bool:
        # Períodos que apenas se tocam (10h-12h e 12h-14h) não conflitam.
        return self.inicio < outro.fim and outro.inicio < self.fim
