from contextlib import AbstractContextManager
from datetime import datetime
from typing import Protocol

from reservas.domain.reserva import Reserva

from reservas.domain.eventos import Evento
from reservas.domain.models import Sala, Usuario


class RepositorioSalas(Protocol):
    def obter(self, sala_id: int) -> Sala | None: ...


class RepositorioUsuarios(Protocol):
    def obter(self, usuario_id: int) -> Usuario | None: ...


class RepositorioReservas(Protocol):
    def proximo_id(self) -> int: ...

    def obter(self, reserva_id: int) -> Reserva | None: ...

    def salvar(self, reserva: Reserva) -> None: ...

    def confirmadas_da_sala(self, sala_id: int) -> list[Reserva]: ...

    def fila_da_sala(self, sala_id: int) -> list[Reserva]: ...

    def bloquear_sala(self, sala_id: int) -> AbstractContextManager[None]:
        """Exclusão mútua por sala: verificar e gravar viram uma operação só."""
        ...


class Observador(Protocol):
    def atualizar(self, evento: Evento) -> None: ...


class PublicadorDeEventos(Protocol):
    def publicar(self, evento: Evento) -> None: ...


class Relogio(Protocol):
    def agora(self) -> datetime: ...
