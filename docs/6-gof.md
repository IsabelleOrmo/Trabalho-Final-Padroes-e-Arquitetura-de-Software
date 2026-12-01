# Padrões GoF

O projeto utiliza padrões de projeto GoF para organizar as regras de negócio do sistema de reservas, permitindo separar comportamentos que possuem responsabilidades distintas e que podem variar ao longo do desenvolvimento.

## 1. State

**Categoria:** Comportamental.

### Problema

Uma reserva pode apresentar diferentes estados durante seu ciclo de vida: em espera, confirmada ou cancelada.

Cada estado permite operações diferentes. Uma reserva em espera pode ser confirmada ou cancelada, enquanto uma reserva confirmada pode ser cancelada. Uma reserva cancelada não deve permitir novas transições.

Sem uma organização adequada, essas regras poderiam resultar em diversas estruturas condicionais concentradas na classe Reserva.

### Implementação

O padrão State foi utilizado para delegar as transições ao objeto que representa o estado atual da reserva.

A classe Reserva funciona como o contexto do padrão:

```python
def confirmar(self) -> None:
    self.estado.confirmar(self)


def cancelar(self) -> None:
    self.estado.cancelar(self)


def definir_estado(self, novo: EstadoReserva) -> None:
    self.estado = novo
```

Evidência: [reserva.py — linhas 29 a 36](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/reserva.py#L29-L36).

Cada estado concreto define as transições permitidas:

```python
class EmEspera(EstadoReserva):
    nome = "EM_ESPERA"
    aguarda_vaga = True

    def confirmar(self, reserva: Reserva) -> None:
        reserva.definir_estado(Confirmada())

    def cancelar(self, reserva: Reserva) -> None:
        reserva.definir_estado(Cancelada())
```

Evidência: [estados.py — linhas 28 a 36](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/estados.py#L28-L36).

A classe EstadoReserva define o comportamento padrão para transições inválidas, lançando uma exceção específica.

```python
def confirmar(self, reserva: Reserva) -> None:
    raise TransicaoInvalidaError(self._mensagem("confirmar"))


def cancelar(self, reserva: Reserva) -> None:
    raise TransicaoInvalidaError(self._mensagem("cancelar"))
```

Evidência: [estados.py — linhas 18 a 25](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/estados.py#L18-L25).

### Diagrama de classes

```mermaid
classDiagram
    class Reserva {
        +int id
        +int sala_id
        +int usuario_id
        +EstadoReserva estado
        +confirmar()
        +cancelar()
        +definir_estado(novo)
    }

    class EstadoReserva {
        +str nome
        +bool ocupa_sala
        +bool aguarda_vaga
        +confirmar(reserva)
        +cancelar(reserva)
    }

    class EmEspera {
        +confirmar(reserva)
        +cancelar(reserva)
    }

    class Confirmada {
        +cancelar(reserva)
    }

    class Cancelada

    Reserva --> EstadoReserva : delega transicoes
    EstadoReserva <|-- EmEspera
    EstadoReserva <|-- Confirmada
    EstadoReserva <|-- Cancelada
```

### Benefícios

- Centralização das regras de cada estado em uma classe específica.
- Redução da necessidade de estruturas condicionais na classe Reserva.
- Tratamento explícito das transições inválidas.
- Maior facilidade para testar e modificar os comportamentos de cada estado.

### Custos

- Aumento da quantidade de classes no domínio.
- Introdução de um nível adicional de indireção entre a reserva e suas operações.
- Necessidade de compreender as classes de estado para acompanhar o fluxo completo das transições.

Referência: [Refactoring Guru — State](https://refactoring.guru/design-patterns/state).

---

## 2. Strategy

**Categoria:** Comportamental.

### Problema

O sistema possui regras de cancelamento que podem variar de acordo com a política adotada.

Uma política pode permitir cancelamentos gratuitos, enquanto outra pode cobrar uma multa quando o cancelamento ocorre próximo ao início da reserva.

Além disso, a prioridade de atendimento na fila pode variar conforme o perfil do usuário.

Concentrar essas regras em uma única classe dificultaria a manutenção e a inclusão de novas políticas.

### Implementação

O padrão Strategy foi utilizado para separar os algoritmos de cancelamento e prioridade em classes específicas.

O contrato das estratégias de cancelamento é definido por um Protocol:

```python
class PoliticaCancelamento(Protocol):
    def multa(self, reserva: Reserva, agora: datetime) -> Decimal: ...
```

Evidência: [politicas.py — linhas 17 a 18](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/politicas.py#L17-L18).

A estratégia de cancelamento gratuito não aplica multas:

```python
class CancelamentoGratuito:
    def multa(self, reserva: Reserva, agora: datetime) -> Decimal:
        return SEM_MULTA
```

Evidência: [politicas.py — linhas 21 a 23](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/politicas.py#L21-L23).

A estratégia de cancelamento com antecedência utiliza um intervalo de tempo e um valor de multa configuráveis:

```python
class CancelamentoComAntecedencia:
    """Cobra multa fixa se o cancelamento vier perto demais do início."""

    def __init__(self, antecedencia: timedelta, valor: Decimal) -> None:
        self._antecedencia = antecedencia
        self._valor = valor

    def multa(self, reserva: Reserva, agora: datetime) -> Decimal:
        if reserva.periodo.inicio - agora >= self._antecedencia:
            return SEM_MULTA
        return self._valor
```

Evidência: [politicas.py — linhas 26 a 36](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/politicas.py#L26-L36).

O mesmo princípio é utilizado para definir a prioridade dos usuários:

```python
class PoliticaPrioridade(Protocol):
    def nivel(self, perfil: Perfil) -> int:
        """Menor número = atendido primeiro na fila."""
        ...


class PrioridadePorPerfil:
    _NIVEIS = {Perfil.PROFESSOR: 0, Perfil.ALUNO: 1, Perfil.VISITANTE: 2}

    def nivel(self, perfil: Perfil) -> int:
        return self._NIVEIS[perfil]
```

Evidência: [politicas.py — linhas 39 a 49](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/blob/962d07584ef2730a950076183e8d6229b5c70d4d/src/reservas/domain/politicas.py#L39-L49).

A política estabelece que professores possuem prioridade sobre alunos, que possuem prioridade sobre visitantes.

As estratégias de cancelamento e prioridade possuem contratos independentes, pois representam regras de negócio diferentes.

### Diagrama de classes

```mermaid
classDiagram
    class PoliticaCancelamento {
        <<interface>>
        +multa(reserva, agora) Decimal
    }

    class CancelamentoGratuito {
        +multa(reserva, agora) Decimal
    }

    class CancelamentoComAntecedencia {
        -timedelta _antecedencia
        -Decimal _valor
        +multa(reserva, agora) Decimal
    }

    class PoliticaPrioridade {
        <<interface>>
        +nivel(perfil) int
    }

    class PrioridadePorPerfil {
        -_NIVEIS
        +nivel(perfil) int
    }

    PoliticaCancelamento <|.. CancelamentoGratuito
    PoliticaCancelamento <|.. CancelamentoComAntecedencia
    PoliticaPrioridade <|.. PrioridadePorPerfil
```

As relações de realização representam a compatibilidade estrutural com os Protocols do Python, sem exigir herança explícita.

### Benefícios

- Separação das diferentes políticas de negócio.
- Possibilidade de adicionar novas estratégias sem modificar as estratégias existentes.
- Maior facilidade para testar individualmente cada algoritmo.
- Redução do acoplamento entre os contratos das políticas e suas implementações concretas.

### Custos

- Aumento da quantidade de classes e contratos.
- Necessidade de selecionar e configurar a estratégia adequada.
- Introdução de um nível adicional de indireção na execução das regras.
- Maior complexidade de organização em comparação com uma implementação baseada apenas em condicionais.

Na versão analisada, os contratos e as estratégias concretas estão implementados no domínio. A integração dessas estratégias com a camada de aplicação ainda precisa ser documentada após sua implementação.

Referência: [Refactoring Guru — Strategy](https://refactoring.guru/design-patterns/strategy).

---

## Pendências

A documentação do terceiro padrão GoF será acrescentada após a disponibilização de sua implementação, incluindo as evidências no código, o diagrama de classes, a justificativa, os benefícios e os custos.

## Referências

- SHVETS, Alexander. Refactoring Guru: State. s.d. Disponível em: https://refactoring.guru/design-patterns/state

- SHVETS, Alexander. Refactoring Guru: Strategy. s.d. Disponível em: https://refactoring.guru/design-patterns/strategy
