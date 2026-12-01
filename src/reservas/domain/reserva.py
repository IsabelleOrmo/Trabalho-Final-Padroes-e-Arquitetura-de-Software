from __future__ import annotations

from dataclasses import dataclass, field

from reservas.domain.estados import EmEspera, EstadoReserva
from reservas.domain.models import Perfil
from reservas.domain.periodo import Periodo


@dataclass
class Reserva:
    """Contexto do padrão State: delega as transições ao estado atual."""

    id: int
    sala_id: int
    usuario_id: int
    perfil: Perfil
    periodo: Periodo
    estado: EstadoReserva = field(default_factory=EmEspera)

    @property
    def ocupa_sala(self) -> bool:
        return self.estado.ocupa_sala

    @property
    def aguarda_vaga(self) -> bool:
        return self.estado.aguarda_vaga

    def confirmar(self) -> None:
        self.estado.confirmar(self)

    def cancelar(self) -> None:
        self.estado.cancelar(self)

    def definir_estado(self, novo: EstadoReserva) -> None:
        self.estado = novo
