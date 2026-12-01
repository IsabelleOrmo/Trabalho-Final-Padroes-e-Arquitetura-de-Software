from fastapi.testclient import TestClient

from reservas.api.app import criar_app
from reservas.composicao import montar_sistema

CORPO = {
    "sala_id": 1,
    "usuario_id": 1,
    "inicio": "2026-12-01T10:00:00-03:00",
    "fim": "2026-12-01T12:00:00-03:00",
}


def cliente() -> TestClient:
    return TestClient(criar_app(montar_sistema()))


def test_health_responde_ok():
    resposta = cliente().get("/health")

    assert resposta.status_code == 200
    assert resposta.json()["status"] == "ok"


def test_reservar_devolve_201_e_correlation_id():
    resposta = cliente().post("/reservas", json=CORPO)

    assert resposta.status_code == 201
    assert resposta.json()["estado"] == "CONFIRMADA"
    assert "x-correlation-id" in resposta.headers


def test_segunda_reserva_no_mesmo_horario_entra_na_fila():
    api = cliente()
    api.post("/reservas", json=CORPO)

    resposta = api.post("/reservas", json={**CORPO, "usuario_id": 2})

    assert resposta.json()["estado"] == "EM_ESPERA"


def test_cancelar_reserva_inexistente_devolve_404():
    assert cliente().delete("/reservas/99").status_code == 404


def test_periodo_invalido_devolve_422():
    corpo = {**CORPO, "fim": CORPO["inicio"]}

    assert cliente().post("/reservas", json=corpo).status_code == 422


def test_desfazer_sem_historico_devolve_409():
    assert cliente().post("/reservas/desfazer").status_code == 409
