# ADR-0005 — Centralização da validação de períodos

## Status

Proposto, com implementação existente.

## Contexto

O gerenciamento de reservas depende da utilização de intervalos de tempo válidos.

Períodos inválidos ou sobrepostos podem comprometer a organização dos horários de utilização das salas e laboratórios.

É necessário garantir que as regras relacionadas aos períodos sejam aplicadas de maneira consistente.

## Decisão

Centralizar a representação e a validação dos intervalos de tempo na classe `Periodo`.

Essa classe é responsável pela validação dos horários de início e fim, pela verificação de informações de fuso horário e pela identificação de sobreposição entre períodos.

A classe também utiliza uma dataclass imutável, evitando alterações diretas nos valores após a criação do objeto.

## Alternativas consideradas

### Representar os horários como atributos independentes

Essa abordagem permitiria armazenar diretamente os horários de início e fim nos modelos, mas poderia gerar duplicação das regras de validação.

### Realizar as validações diretamente nos endpoints

Essa abordagem permitiria validar as informações recebidas pela API, mas dificultaria a reutilização das regras em outras operações do sistema.

## Consequências positivas

- Centralização das regras de validação.
- Redução da possibilidade de duplicação de código.
- Maior consistência na representação dos períodos.
- Facilidade de reutilização e testes.

## Consequências negativas

- Necessidade de uma classe adicional para representar os intervalos.
- Necessidade de criar um novo objeto quando um período precisar ser alterado.
- Aumento inicial da estrutura do domínio.

## Implementação

A classe `Periodo` foi implementada no PR #2.

- [Pull Request #2](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/pull/2)

Evidência:

- [periodo.py](../src/reservas/domain/periodo.py)
