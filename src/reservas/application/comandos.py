"""Padrão Command: cada ação do usuário vira um objeto que sabe se desfazer."""

from typing import Protocol

from reservas.application.cancelamento_service import (
    CancelamentoService,
    ResultadoCancelamento,
)
from reservas.application.reserva_service import ReservaService, SolicitacaoDeReserva
from reservas.domain.reserva import Reserva

from reservas.domain.errors import ComandoNaoExecutadoError, HistoricoVazioError


class Comando(Protocol):
    def executar(self) -> None: ...

    def desfazer(self) -> None: ...


class ComandoReservar:
    def __init__(
        self,
        reservas: ReservaService,
        cancelamentos: CancelamentoService,
        solicitacao: SolicitacaoDeReserva,
    ) -> None:
        self._reservas = reservas
        self._cancelamentos = cancelamentos
        self._solicitacao = solicitacao
        self._criada: Reserva | None = None

    @property
    def reserva(self) -> Reserva:
        if self._criada is None:
            raise ComandoNaoExecutadoError("Reservar ainda não foi executado.")
        return self._criada

    def executar(self) -> None:
        self._criada = self._reservas.reservar(self._solicitacao)

    def desfazer(self) -> None:
        self._cancelamentos.desfazer_criacao(self.reserva.id)


class ComandoCancelar:
    """Desfazer um cancelamento refaz a reserva; se a vaga já foi ocupada,
    a pessoa entra na fila em vez de recuperar o horário."""

    def __init__(
        self,
        reservas: ReservaService,
        cancelamentos: CancelamentoService,
        reserva_id: int,
    ) -> None:
        self._reservas = reservas
        self._cancelamentos = cancelamentos
        self._reserva_id = reserva_id
        self._resultado: ResultadoCancelamento | None = None

    @property
    def resultado(self) -> ResultadoCancelamento:
        if self._resultado is None:
            raise ComandoNaoExecutadoError("Cancelar ainda não foi executado.")
        return self._resultado

    def executar(self) -> None:
        self._resultado = self._cancelamentos.cancelar(self._reserva_id)

    def desfazer(self) -> None:
        original = self.resultado.reserva
        self._reservas.reservar(
            SolicitacaoDeReserva(
                original.sala_id, original.usuario_id, original.periodo
            )
        )


class HistoricoDeComandos:
    def __init__(self) -> None:
        self._executados: list[Comando] = []

    def executar(self, comando: Comando) -> None:
        comando.executar()
        self._executados.append(comando)

    def desfazer_ultimo(self) -> None:
        if not self._executados:
            raise HistoricoVazioError("Não há nada para desfazer.")
        self._executados.pop().desfazer()
