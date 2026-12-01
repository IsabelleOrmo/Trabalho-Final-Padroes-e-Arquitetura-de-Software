from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from reservas.application.comandos import ComandoReservar
from reservas.application.reserva_service import SolicitacaoDeReserva
from reservas.composicao import Sistema, montar_sistema

from reservas.domain.errors import (
    HistoricoVazioError,
    SalaNaoEncontradaError,
    TransicaoInvalidaError,
)
from reservas.domain.periodo import Periodo

BASE = datetime(2026, 12, 1, 10, tzinfo=UTC)
ANA, BRUNO, CARLA = 1, 2, 3  # professor, aluno, visitante
SALA = 1


class RelogioFixo:
    def __init__(self, agora: datetime) -> None:
        self._agora = agora

    def agora(self) -> datetime:
        return self._agora


def pedido(
    usuario_id: int, inicio_h: int = 10, fim_h: int = 12
) -> SolicitacaoDeReserva:
    periodo = Periodo(BASE.replace(hour=inicio_h), BASE.replace(hour=fim_h))
    return SolicitacaoDeReserva(SALA, usuario_id, periodo)


@pytest.fixture
def sistema() -> Sistema:
    return montar_sistema(RelogioFixo(datetime(2026, 11, 20, 9, tzinfo=UTC)))


def test_sala_livre_confirma_a_reserva(sistema):
    reserva = sistema.reservas.reservar(pedido(ANA))

    assert reserva.estado.nome == "CONFIRMADA"


def test_sala_ocupada_coloca_na_fila(sistema):
    sistema.reservas.reservar(pedido(ANA))

    reserva = sistema.reservas.reservar(pedido(BRUNO, 11, 13))

    assert reserva.estado.nome == "EM_ESPERA"


def test_periodos_adjacentes_nao_vao_para_a_fila(sistema):
    sistema.reservas.reservar(pedido(ANA, 10, 12))

    reserva = sistema.reservas.reservar(pedido(BRUNO, 12, 14))

    assert reserva.estado.nome == "CONFIRMADA"


def test_sala_inexistente_falha(sistema):
    periodo = Periodo(BASE, BASE.replace(hour=12))

    with pytest.raises(SalaNaoEncontradaError):
        sistema.reservas.reservar(SolicitacaoDeReserva(99, ANA, periodo))


def test_cancelar_promove_primeiro_da_fila_por_prioridade(sistema):
    ana = sistema.reservas.reservar(pedido(ANA))
    carla = sistema.reservas.reservar(pedido(CARLA))  # visitante, chegou antes
    bruno = sistema.reservas.reservar(pedido(BRUNO))  # aluno, chegou depois

    sistema.cancelamentos.cancelar(ana.id)

    assert bruno.estado.nome == "CONFIRMADA"
    assert carla.estado.nome == "EM_ESPERA"


def test_cancelar_longe_do_inicio_nao_cobra_multa(sistema):
    reserva = sistema.reservas.reservar(pedido(ANA))

    resultado = sistema.cancelamentos.cancelar(reserva.id)

    assert resultado.multa == Decimal("0.00")


def test_cancelar_perto_do_inicio_cobra_multa():
    sistema = montar_sistema(RelogioFixo(datetime(2026, 12, 1, 8, tzinfo=UTC)))
    reserva = sistema.reservas.reservar(pedido(ANA))

    resultado = sistema.cancelamentos.cancelar(reserva.id)

    assert resultado.multa == Decimal("10.00")


def test_cancelar_reserva_em_espera_nao_cobra_multa():
    sistema = montar_sistema(RelogioFixo(datetime(2026, 12, 1, 8, tzinfo=UTC)))
    sistema.reservas.reservar(pedido(ANA))
    espera = sistema.reservas.reservar(pedido(BRUNO))

    resultado = sistema.cancelamentos.cancelar(espera.id)

    assert resultado.multa == Decimal("0.00")


def test_nao_cancela_duas_vezes(sistema):
    reserva = sistema.reservas.reservar(pedido(ANA))
    sistema.cancelamentos.cancelar(reserva.id)

    with pytest.raises(TransicaoInvalidaError):
        sistema.cancelamentos.cancelar(reserva.id)


def test_desfazer_reserva_libera_a_vaga_e_promove_a_fila(sistema):
    comando = ComandoReservar(sistema.reservas, sistema.cancelamentos, pedido(ANA))
    sistema.historico.executar(comando)
    na_fila = sistema.reservas.reservar(pedido(BRUNO))

    sistema.historico.desfazer_ultimo()

    assert comando.reserva.estado.nome == "CANCELADA"
    assert na_fila.estado.nome == "CONFIRMADA"


def test_desfazer_sem_historico_falha(sistema):
    with pytest.raises(HistoricoVazioError):
        sistema.historico.desfazer_ultimo()


def test_reservas_simultaneas_confirmam_apenas_uma(sistema):
    with ThreadPoolExecutor(max_workers=16) as pool:
        reservas = list(pool.map(sistema.reservas.reservar, [pedido(ANA)] * 40))

    confirmadas = [r for r in reservas if r.estado.nome == "CONFIRMADA"]
    assert len(confirmadas) == 1
