from dataclasses import dataclass

from reservas.domain.reserva import Reserva

from reservas.application.ports import (
    PublicadorDeEventos,
    RepositorioReservas,
    RepositorioSalas,
    RepositorioUsuarios,
)
from reservas.domain.agenda import periodo_livre
from reservas.domain.errors import SalaNaoEncontradaError, UsuarioNaoEncontradoError
from reservas.domain.eventos import Evento, ReservaConfirmada, ReservaEmEspera
from reservas.domain.models import Usuario
from reservas.domain.periodo import Periodo


@dataclass(frozen=True)
class SolicitacaoDeReserva:
    sala_id: int
    usuario_id: int
    periodo: Periodo


class ReservaService:
    """Caso de uso: reservar uma sala ou entrar na fila se ela estiver ocupada."""

    def __init__(
        self,
        salas: RepositorioSalas,
        usuarios: RepositorioUsuarios,
        reservas: RepositorioReservas,
        publicador: PublicadorDeEventos,
    ) -> None:
        self._salas = salas
        self._usuarios = usuarios
        self._reservas = reservas
        self._publicador = publicador

    def reservar(self, solicitacao: SolicitacaoDeReserva) -> Reserva:
        self._exigir_sala_existente(solicitacao.sala_id)
        usuario = self._obter_usuario(solicitacao.usuario_id)
        reserva = Reserva(
            id=self._reservas.proximo_id(),
            sala_id=solicitacao.sala_id,
            usuario_id=usuario.id,
            perfil=usuario.perfil,
            periodo=solicitacao.periodo,
        )
        with self._reservas.bloquear_sala(reserva.sala_id):
            evento = self._confirmar_ou_enfileirar(reserva)
            self._reservas.salvar(reserva)
        self._publicador.publicar(evento)
        return reserva

    def _confirmar_ou_enfileirar(self, reserva: Reserva) -> Evento:
        confirmadas = self._reservas.confirmadas_da_sala(reserva.sala_id)
        if periodo_livre(confirmadas, reserva.periodo):
            reserva.confirmar()
            return ReservaConfirmada.de(reserva)
        return ReservaEmEspera.de(reserva)

    def _exigir_sala_existente(self, sala_id: int) -> None:
        if self._salas.obter(sala_id) is None:
            raise SalaNaoEncontradaError(sala_id)

    def _obter_usuario(self, usuario_id: int) -> Usuario:
        usuario = self._usuarios.obter(usuario_id)
        if usuario is None:
            raise UsuarioNaoEncontradoError(usuario_id)
        return usuario
