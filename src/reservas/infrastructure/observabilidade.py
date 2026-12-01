"""Padrão transversal: observabilidade com logs estruturados em JSON."""

import json
import logging
from dataclasses import asdict

from reservas.domain.eventos import Evento


class FormatadorJson(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        conteudo = {
            "nivel": record.levelname,
            "logger": record.name,
            "mensagem": record.getMessage(),
            **getattr(record, "campos", {}),
        }
        return json.dumps(conteudo, ensure_ascii=False, default=str)


def configurar_logs(nivel: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(FormatadorJson())
    raiz = logging.getLogger()
    raiz.handlers = [handler]
    raiz.setLevel(nivel)


class RegistradorDeEventos:
    """Observador que registra cada evento de domínio como um log estruturado."""

    def __init__(self) -> None:
        self._log = logging.getLogger("reservas.eventos")

    def atualizar(self, evento: Evento) -> None:
        self._log.info(type(evento).__name__, extra={"campos": asdict(evento)})
