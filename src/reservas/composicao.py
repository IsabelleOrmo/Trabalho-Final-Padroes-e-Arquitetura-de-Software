"""Raiz de composição: o único lugar que conhece as implementações concretas."""

from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal

from reservas.application.cancelamento_service import CancelamentoService
from reservas.application.comandos import HistoricoDeComandos
from reservas.application.ports import Relogio
from reservas.application.promotor_da_fila import PromotorDaFila
from reservas.application.reserva_service import ReservaService
from reservas.domain.models import Perfil, Sala, Usuario
from reservas.domain.politicas import CancelamentoComAntecedencia, PrioridadePorPerfil
from reservas.infrastructure.barramento import BarramentoDeEventos
from reservas.infrastructure.memoria import (
    RepositorioReservasMemoria,
    RepositorioSalasMemoria,
    RepositorioUsuariosMemoria,
)
from reservas.infrastructure.observabilidade import RegistradorDeEventos
from reservas.infrastructure.relogio import RelogioDoSistema

SALAS_DEMO = [Sala(1, "Laboratório 101", 30), Sala(2, "Sala de Reuniões", 8)]
USUARIOS_DEMO = [
    Usuario(1, "Ana", Perfil.PROFESSOR),
    Usuario(2, "Bruno", Perfil.ALUNO),
    Usuario(3, "Carla", Perfil.VISITANTE),
]


@dataclass
class Sistema:
    reservas: ReservaService
    cancelamentos: CancelamentoService
    historico: HistoricoDeComandos
    repositorio: RepositorioReservasMemoria


def montar_sistema(relogio: Relogio | None = None) -> Sistema:
    repositorio = RepositorioReservasMemoria()
    barramento = BarramentoDeEventos()
    barramento.inscrever(RegistradorDeEventos())
    barramento.inscrever(PromotorDaFila(repositorio, PrioridadePorPerfil(), barramento))
    politica = CancelamentoComAntecedencia(timedelta(hours=24), Decimal("10.00"))
    return Sistema(
        reservas=ReservaService(
            RepositorioSalasMemoria(SALAS_DEMO),
            RepositorioUsuariosMemoria(USUARIOS_DEMO),
            repositorio,
            barramento,
        ),
        cancelamentos=CancelamentoService(
            repositorio, politica, barramento, relogio or RelogioDoSistema()
        ),
        historico=HistoricoDeComandos(),
        repositorio=repositorio,
    )
