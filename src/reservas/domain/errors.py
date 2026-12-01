class ReservasError(Exception):
    """Erro base de todas as regras de negócio de reservas."""


class PeriodoInvalidoError(ReservasError):
    """O período informado não é válido."""


class NaoEncontradoError(ReservasError):
    """Base para entidades que não existem."""


class SalaNaoEncontradaError(NaoEncontradoError):
    """A sala informada não existe."""


class UsuarioNaoEncontradoError(NaoEncontradoError):
    """O usuário informado não existe."""


class ReservaNaoEncontradaError(NaoEncontradoError):
    """A reserva informada não existe."""


class TransicaoInvalidaError(ReservasError):
    """A reserva não pode mudar para o estado pedido a partir do estado atual."""


class HistoricoVazioError(ReservasError):
    """Não há nenhum comando para desfazer."""


class ComandoNaoExecutadoError(ReservasError):
    """O comando precisa ser executado antes de ser desfeito."""
