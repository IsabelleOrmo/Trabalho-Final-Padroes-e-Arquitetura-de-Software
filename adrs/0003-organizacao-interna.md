# ADR-0003 — Separação das responsabilidades do domínio

## Status

Proposto, com implementação parcial existente.

## Contexto

O sistema possui modelos, regras de negócio e exceções relacionadas ao gerenciamento de reservas.

A concentração dessas responsabilidades em um único módulo poderia dificultar a manutenção e a evolução do código.

## Decisão

Organizar o código em módulos com responsabilidades específicas, mantendo as regras de negócio concentradas no domínio da aplicação.

A estrutura inicial do domínio é composta pelos seguintes arquivos:

- `models.py`: modelos e perfis de usuários.
- `periodo.py`: representação e validação dos períodos.
- `errors.py`: exceções específicas do domínio.

A organização deverá ser preservada durante a implementação das demais funcionalidades.

## Alternativas consideradas

### Concentrar todo o código em um único arquivo

Essa alternativa reduziria a quantidade inicial de arquivos, mas dificultaria a localização das responsabilidades e a manutenção do sistema.

### Implementar as regras de negócio diretamente na API

Essa alternativa reduziria a separação entre componentes, mas aumentaria o acoplamento entre as regras de negócio e o framework utilizado.

## Consequências positivas

- Maior organização do código.
- Facilidade de manutenção e evolução.
- Separação das responsabilidades.
- Possibilidade de testar as regras de negócio isoladamente.

## Consequências negativas

- Aumento da quantidade de arquivos.
- Maior esforço inicial de organização.
- Necessidade de definir claramente as responsabilidades dos módulos.

## Implementação

A organização inicial do domínio foi implementada no PR #2.

- [Pull Request #2](https://github.com/IsabelleOrmo/Trabalho-Final-Padroes-e-Arquitetura-de-Software/pull/2)

Evidências:

- [models.py](../src/reservas/domain/models.py)
- [periodo.py](../src/reservas/domain/periodo.py)
- [errors.py](../src/reservas/domain/errors.py)
