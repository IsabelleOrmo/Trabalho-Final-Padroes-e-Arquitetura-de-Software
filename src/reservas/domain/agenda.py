from collections.abc import Iterable

from reservas.domain.reserva import Reserva

from reservas.domain.periodo import Periodo


def periodo_livre(confirmadas: Iterable[Reserva], periodo: Periodo) -> bool:
    """Diz se o período não conflita com nenhuma reserva confirmada."""
    return not any(reserva.periodo.conflita_com(periodo) for reserva in confirmadas)
