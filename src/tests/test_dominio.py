from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from reservas.domain.politicas import (
    CancelamentoComAntecedencia,
    CancelamentoGratuito,
    PrioridadePorPerfil,
)

from reservas.domain.errors import PeriodoInvalidoError, TransicaoInvalidaError
from reservas.domain.models import Perfil
from reservas.domain.periodo import Periodo
from reservas.domain.reserva import Reserva

BASE = datetime(2026, 12, 1, 10, tzinfo=UTC)


def periodo(inicio_h: int, fim_h: int) -> Periodo:
    return Periodo(BASE.replace(hour=inicio_h), BASE.replace(hour=fim_h))


def nova_reserva() -> Reserva:
    return Reserva(1, 1, 1, Perfil.ALUNO, periodo(10, 12))


def test_periodos_que_se_sobrepoem_conflitam():
    assert periodo(10, 12).conflita_com(periodo(11, 13))


def test_periodos_que_apenas_se_tocam_nao_conflitam():
    assert not periodo(10, 12).conflita_com(periodo(12, 14))


def test_periodo_com_fim_antes_do_inicio_e_invalido():
    with pytest.raises(PeriodoInvalidoError):
        periodo(12, 10)


def test_periodo_sem_fuso_horario_e_invalido():
    with pytest.raises(PeriodoInvalidoError):
        Periodo(datetime(2026, 12, 1, 10), datetime(2026, 12, 1, 12))


def test_reserva_nasce_em_espera_e_pode_ser_confirmada_e_cancelada():
    reserva = nova_reserva()
    assert reserva.estado.nome == "EM_ESPERA"

    reserva.confirmar()
    assert reserva.ocupa_sala

    reserva.cancelar()
    assert reserva.estado.nome == "CANCELADA"


def test_reserva_cancelada_nao_aceita_mais_transicoes():
    reserva = nova_reserva()
    reserva.cancelar()

    with pytest.raises(TransicaoInvalidaError):
        reserva.confirmar()
    with pytest.raises(TransicaoInvalidaError):
        reserva.cancelar()


def test_reserva_confirmada_nao_pode_ser_confirmada_de_novo():
    reserva = nova_reserva()
    reserva.confirmar()

    with pytest.raises(TransicaoInvalidaError):
        reserva.confirmar()


def test_multa_so_quando_cancela_perto_do_inicio():
    politica = CancelamentoComAntecedencia(timedelta(hours=24), Decimal("10.00"))
    reserva = nova_reserva()

    longe = reserva.periodo.inicio - timedelta(hours=48)
    perto = reserva.periodo.inicio - timedelta(hours=2)

    assert politica.multa(reserva, longe) == Decimal("0.00")
    assert politica.multa(reserva, perto) == Decimal("10.00")


def test_cancelamento_gratuito_nunca_cobra():
    reserva = nova_reserva()
    assert CancelamentoGratuito().multa(reserva, reserva.periodo.inicio) == 0


def test_professor_tem_prioridade_sobre_aluno_e_visitante():
    prioridade = PrioridadePorPerfil()
    niveis = [
        prioridade.nivel(p) for p in (Perfil.PROFESSOR, Perfil.ALUNO, Perfil.VISITANTE)
    ]
    assert niveis == sorted(niveis)
