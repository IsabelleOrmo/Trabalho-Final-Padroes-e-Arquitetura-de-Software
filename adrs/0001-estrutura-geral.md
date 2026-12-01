# ADR-0001 — Adoção de uma arquitetura monolítica

## Status

Proposto.

## Contexto

O sistema de gerenciamento de reservas de salas e laboratórios precisa integrar as operações de reserva, cancelamento, validação de horários e notificação de usuários.

Considerando o escopo do projeto, é necessário definir uma estrutura arquitetural que permita organizar essas funcionalidades sem introduzir complexidade desnecessária.

## Decisão

Propõe-se a adoção de uma arquitetura monolítica, na qual as funcionalidades do sistema serão organizadas em uma única aplicação Python, com separação interna de responsabilidades.

A escolha busca simplificar o desenvolvimento, a execução e a manutenção do sistema.

## Alternativas consideradas

### Microsserviços

A divisão das funcionalidades em serviços independentes permitiria maior autonomia e escalabilidade individual.

Entretanto, essa abordagem foi considerada inadequada para o escopo atual devido à complexidade de comunicação, implantação e gerenciamento dos serviços.

### Arquitetura serverless

A utilização de funções independentes permitiria executar funcionalidades sob demanda.

Entretanto, introduziria dependências de infraestrutura e dificuldades adicionais no desenvolvimento e na execução local.

## Consequências positivas

- Simplificação do desenvolvimento e da implantação.
- Menor complexidade de infraestrutura.
- Facilidade de comunicação entre os componentes internos.
- Maior facilidade de execução local.

## Consequências negativas

- Escalabilidade individual limitada.
- Necessidade de manter uma boa separação interna das responsabilidades.
- Possibilidade de aumento do acoplamento conforme o sistema cresce.

## Implementação

PR de implementação: pendente de definição.

A decisão deverá ser validada pelo grupo conforme a evolução do projeto.
