# ADR-0002 — Separação do armazenamento de dados

## Status

Proposto.

## Contexto

O sistema necessita armazenar e recuperar informações relacionadas aos usuários, salas, laboratórios e reservas.

As regras de negócio não devem depender diretamente da tecnologia utilizada para armazenar essas informações, evitando que mudanças no armazenamento comprometam o funcionamento do domínio.

## Decisão

Propõe-se separar as responsabilidades de armazenamento das regras de negócio do sistema.

A tecnologia de armazenamento deverá ser definida conforme as necessidades do projeto e validada pelo grupo.

## Alternativas consideradas

### Armazenamento diretamente nas classes de domínio

Essa abordagem reduziria a quantidade inicial de componentes, mas aumentaria o acoplamento entre as regras de negócio e o mecanismo de armazenamento.

### Armazenamento diretamente nos endpoints da API

Essa abordagem simplificaria a implementação inicial, mas misturaria responsabilidades de comunicação, armazenamento e regras de negócio.

## Consequências positivas

- Menor acoplamento entre o domínio e o armazenamento.
- Facilidade de manutenção.
- Possibilidade de substituir o mecanismo de armazenamento.
- Maior facilidade para testar as regras de negócio isoladamente.

## Consequências negativas

- Necessidade de componentes adicionais.
- Maior esforço inicial de implementação.
- Aumento da quantidade de abstrações do sistema.

## Implementação

PR de implementação: pendente.

A tecnologia de armazenamento ainda deverá ser definida pelo grupo.
