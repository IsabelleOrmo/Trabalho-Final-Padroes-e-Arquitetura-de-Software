# Conclusão

O desenvolvimento do sistema de gerenciamento de reservas de salas e laboratórios permitiu aplicar, em um contexto prático, os conceitos estudados na disciplina de Padrões e Arquitetura de Software.

## O que funcionou

A separação das responsabilidades do domínio em módulos específicos contribuiu para uma melhor organização do código, facilitando sua compreensão e manutenção.

A centralização das regras de validação de períodos permitiu reutilizar a lógica de identificação de conflitos, enquanto a utilização de exceções específicas tornou mais explícito o tratamento dos erros de negócio.

A implementação do padrão State permitiu organizar as transições entre os estados de uma reserva, evitando concentrar todos os comportamentos em uma única classe.

O padrão Strategy possibilitou separar as diferentes políticas de cancelamento e prioridade, permitindo a inclusão de novas regras com menor impacto nas implementações existentes.

A utilização de ADRs contribuiu para o registro das decisões arquiteturais e de suas justificativas.

Além disso, o uso de branches, Pull Requests, Ruff e GitHub Actions auxiliou na organização do desenvolvimento colaborativo e na verificação da qualidade do código.

## O que não funcionou

Um dos desafios encontrados foi manter a documentação sincronizada com o desenvolvimento do código, uma vez que diferentes funcionalidades foram desenvolvidas paralelamente pelos integrantes do grupo.

A existência de implementações em branches distintas também dificultou a documentação de algumas funcionalidades antes de sua integração.

Algumas decisões arquiteturais precisaram ser registradas inicialmente como propostas, dependendo da evolução da implementação para sua validação definitiva.

## O que faríamos diferente

Em um próximo projeto, buscaríamos:

- Definir as principais decisões arquiteturais antes de iniciar a implementação.
- Atualizar a documentação simultaneamente ao desenvolvimento das funcionalidades.
- Realizar integrações mais frequentes entre as branches.
- Desenvolver testes automatizados juntamente com as funcionalidades.
- Registrar as evidências dos padrões e princípios aplicados durante a criação dos Pull Requests.
- Planejar antecipadamente a aplicação dos padrões transversais.

## Considerações finais

O projeto permitiu compreender que a qualidade de um sistema não depende exclusivamente do funcionamento de suas funcionalidades, mas também da organização do código, da separação de responsabilidades e das decisões arquiteturais adotadas.

A aplicação de padrões de projeto deve considerar problemas concretos e os custos associados às soluções. Embora os padrões possam facilitar a manutenção e a evolução do sistema, também podem aumentar a quantidade de classes e a complexidade estrutural.

Dessa forma, o desenvolvimento reforçou a importância de equilibrar simplicidade, qualidade, manutenção e evolução do software.

# Referências

- [AUTOR DO LIVRO]. [Título do livro da disciplina]. [Ano]. Disponível em: [link].

- SHVETS, Alexander. Refactoring Guru: Design Patterns. s.d. Disponível em: https://refactoring.guru/design-patterns

- SHVETS, Alexander. Refactoring Guru: State. s.d. Disponível em: https://refactoring.guru/design-patterns/state

- SHVETS, Alexander. Refactoring Guru: Strategy. s.d. Disponível em: https://refactoring.guru/design-patterns/strategy

- SHVETS, Alexander. Refactoring Guru: Code Smells. s.d. Disponível em: https://refactoring.guru/refactoring/smells

- SHVETS, Alexander. Refactoring Guru: Refactoring Techniques. s.d. Disponível em: https://refactoring.guru/refactoring/techniques

- ISO; IEC. ISO/IEC 25010:2023 — Product quality model. 2023. Disponível em: https://www.iso.org/standard/78176.html

- ASTRAL. Ruff Documentation. s.d. Disponível em: https://docs.astral.sh/ruff/

- PYTEST DEVELOPMENT TEAM. pytest Documentation. s.d. Disponível em: https://docs.pytest.org/

- GITHUB. GitHub Actions Documentation. s.d. Disponível em: https://docs.github.com/en/actions

- PYTHON SOFTWARE FOUNDATION. Python 3.12 Documentation. 2023. Disponível em: https://docs.python.org/3.12/

- RAMÍREZ, Sebastián. FastAPI Documentation. s.d. Disponível em: https://fastapi.tiangolo.com/
