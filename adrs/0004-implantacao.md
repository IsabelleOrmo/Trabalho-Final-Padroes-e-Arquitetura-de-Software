# ADR-0004 — Execução local da aplicação

## Status

Proposto.

## Contexto

O sistema precisa ser executado pelos integrantes do grupo durante o desenvolvimento e pelos responsáveis pela avaliação do projeto.

É necessário definir uma forma de execução que facilite a instalação das dependências e a utilização da API.

## Decisão

Propõe-se a execução local da aplicação Python utilizando um ambiente virtual e o servidor Uvicorn.

As dependências necessárias serão gerenciadas pelo arquivo `requirements.txt`.

O FastAPI e o Uvicorn já estão declarados entre as dependências do projeto.

## Alternativas consideradas

### Implantação utilizando Docker

A utilização de contêineres permitiria maior padronização do ambiente de execução.

Entretanto, adicionaria configurações e dependências de infraestrutura que não são indispensáveis para a execução inicial do projeto.

### Implantação em serviços de nuvem

A hospedagem em nuvem permitiria disponibilizar a aplicação remotamente.

Entretanto, exigiria configurações adicionais de infraestrutura e poderia gerar custos.

## Consequências positivas

- Facilidade de execução durante o desenvolvimento.
- Menor necessidade de infraestrutura adicional.
- Simplificação da instalação e configuração inicial.
- Ausência de custos obrigatórios de hospedagem.

## Consequências negativas

- Dependência da configuração do ambiente local.
- Possibilidade de diferenças entre os ambientes dos integrantes.
- Ausência de disponibilidade remota por padrão.

## Implementação

Evidência inicial:

- [requirements.txt](../requirements.txt)

PR de implementação da execução da API: pendente.

A forma definitiva de implantação deverá ser validada pelo grupo.
