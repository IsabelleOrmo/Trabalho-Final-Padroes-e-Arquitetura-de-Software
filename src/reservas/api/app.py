import logging
import time
from uuid import uuid4

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import AwareDatetime, BaseModel

from reservas.application.comandos import ComandoCancelar, ComandoReservar
from reservas.application.reserva_service import SolicitacaoDeReserva
from reservas.composicao import Sistema, montar_sistema
from reservas.domain.errors import (
    HistoricoVazioError,
    NaoEncontradoError,
    PeriodoInvalidoError,
    ReservasError,
    TransicaoInvalidaError,
)
from reservas.domain.periodo import Periodo
from reservas.infrastructure.observabilidade import configurar_logs

STATUS_POR_ERRO = {
    NaoEncontradoError: 404,
    PeriodoInvalidoError: 422,
    TransicaoInvalidaError: 409,
    HistoricoVazioError: 409,
}


class ReservaEntrada(BaseModel):
    sala_id: int
    usuario_id: int
    inicio: AwareDatetime
    fim: AwareDatetime


class ReservaSaida(BaseModel):
    id: int
    sala_id: int
    usuario_id: int
    estado: str


class CancelamentoSaida(BaseModel):
    reserva_id: int
    multa: str


def _status_http(erro: ReservasError) -> int:
    return next(
        (status for tipo, status in STATUS_POR_ERRO.items() if isinstance(erro, tipo)),
        400,
    )


def criar_app(sistema: Sistema | None = None) -> FastAPI:
    sistema = sistema or montar_sistema()
    configurar_logs()
    log = logging.getLogger("reservas.http")
    app = FastAPI(title="SalaCerta")

    @app.middleware("http")
    async def registrar_requisicao(request: Request, call_next):
        correlation_id = request.headers.get("x-correlation-id", str(uuid4()))
        inicio = time.perf_counter()
        resposta = await call_next(request)
        campos = {
            "correlation_id": correlation_id,
            "metodo": request.method,
            "rota": request.url.path,
            "status": resposta.status_code,
            "duracao_ms": round((time.perf_counter() - inicio) * 1000, 2),
        }
        log.info("requisicao", extra={"campos": campos})
        resposta.headers["x-correlation-id"] = correlation_id
        return resposta

    @app.exception_handler(ReservasError)
    async def tratar_erro_de_dominio(request: Request, erro: ReservasError):
        conteudo = {"erro": type(erro).__name__, "detalhe": str(erro)}
        return JSONResponse(status_code=_status_http(erro), content=conteudo)

    @app.post("/reservas", status_code=201)
    def reservar(entrada: ReservaEntrada) -> ReservaSaida:
        periodo = Periodo(entrada.inicio, entrada.fim)
        solicitacao = SolicitacaoDeReserva(entrada.sala_id, entrada.usuario_id, periodo)
        comando = ComandoReservar(sistema.reservas, sistema.cancelamentos, solicitacao)
        sistema.historico.executar(comando)
        reserva = comando.reserva
        return ReservaSaida(
            id=reserva.id,
            sala_id=reserva.sala_id,
            usuario_id=reserva.usuario_id,
            estado=reserva.estado.nome,
        )

    @app.delete("/reservas/{reserva_id}")
    def cancelar(reserva_id: int) -> CancelamentoSaida:
        comando = ComandoCancelar(sistema.reservas, sistema.cancelamentos, reserva_id)
        sistema.historico.executar(comando)
        return CancelamentoSaida(
            reserva_id=reserva_id, multa=str(comando.resultado.multa)
        )

    @app.post("/reservas/desfazer")
    def desfazer_ultimo() -> dict[str, str]:
        # Histórico global só para demonstrar o Command; um sistema real o
        # manteria por sessão ou por usuário.
        sistema.historico.desfazer_ultimo()
        return {"status": "desfeito"}

    @app.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "reservas": sistema.repositorio.total()}

    return app


app = criar_app()
