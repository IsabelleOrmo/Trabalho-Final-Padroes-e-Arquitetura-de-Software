import itertools
import threading
from collections.abc import Iterable, Iterator
from contextlib import contextmanager

from reservas.domain.reserva import Reserva

from reservas.domain.models import Sala, Usuario


class RepositorioSalasMemoria:
    def __init__(self, salas: Iterable[Sala]) -> None:
        self._por_id = {sala.id: sala for sala in salas}

    def obter(self, sala_id: int) -> Sala | None:
        return self._por_id.get(sala_id)


class RepositorioUsuariosMemoria:
    def __init__(self, usuarios: Iterable[Usuario]) -> None:
        self._por_id = {usuario.id: usuario for usuario in usuarios}

    def obter(self, usuario_id: int) -> Usuario | None:
        return self._por_id.get(usuario_id)


class RepositorioReservasMemoria:
    def __init__(self) -> None:
        self._itens: dict[int, Reserva] = {}
        self._ids = itertools.count(1)
        self._trava_interna = threading.Lock()
        self._travas_por_sala: dict[int, threading.RLock] = {}

    def proximo_id(self) -> int:
        with self._trava_interna:
            return next(self._ids)

    def obter(self, reserva_id: int) -> Reserva | None:
        with self._trava_interna:
            return self._itens.get(reserva_id)

    def salvar(self, reserva: Reserva) -> None:
        with self._trava_interna:
            self._itens[reserva.id] = reserva

    def confirmadas_da_sala(self, sala_id: int) -> list[Reserva]:
        return [r for r in self._da_sala(sala_id) if r.ocupa_sala]

    def fila_da_sala(self, sala_id: int) -> list[Reserva]:
        return [r for r in self._da_sala(sala_id) if r.aguarda_vaga]

    def total(self) -> int:
        with self._trava_interna:
            return len(self._itens)

    @contextmanager
    def bloquear_sala(self, sala_id: int) -> Iterator[None]:
        with self._trava_interna:
            trava = self._travas_por_sala.setdefault(sala_id, threading.RLock())
        with trava:
            yield

    def _da_sala(self, sala_id: int) -> list[Reserva]:
        with self._trava_interna:
            return [r for r in self._itens.values() if r.sala_id == sala_id]
