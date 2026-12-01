# 2. Atributos de qualidade

Considerando o objetivo do sistema de gerenciamento de reservas de salas e laboratórios, foram selecionados três atributos de qualidade prioritários, seguindo a ISO/IEC 25010:2023: adequação funcional, manutenibilidade e confiabilidade.

## 2.1 Adequação funcional

A adequação funcional é importante para garantir que o sistema execute corretamente as operações de reserva e cancelamento, respeitando as regras de negócio e os períodos de utilização dos espaços.

Esse atributo foi priorizado em relação à capacidade de interação, pois o foco do projeto está no funcionamento da API e na execução correta das regras de negócio.

### Decisão arquitetural

ADR-0005 — Centralização da validação de períodos (proposto).

A centralização das regras relacionadas aos intervalos de tempo na classe `Periodo` permite que as validações sejam reutilizadas em diferentes operações do sistema.

Evidência no código: [periodo.py](../src/reservas/domain/periodo.py).

### Medida observável

- Rejeitar 100% dos períodos inválidos nos cenários de teste.
- Identificar corretamente os conflitos entre períodos.
- Permitir períodos consecutivos que não apresentem sobreposição.

## 2.2 Manutenibilidade

A manutenibilidade foi selecionada devido à necessidade de facilitar alterações nas regras de negócio, correções de erros e implementação de novas funcionalidades.

Esse atributo foi priorizado em relação à eficiência de desempenho, pois, considerando o escopo do projeto, a facilidade de manutenção e evolução do código representa uma necessidade mais imediata do que a otimização de desempenho.

### Decisão arquitetural

ADR-0003 — Organização interna do código (proposto).

A organização do domínio em módulos separados permite distribuir as responsabilidades entre diferentes arquivos, evitando a concentração de regras e modelos em um único módulo.

Essa organização pode ser observada nos seguintes arquivos:

- [models.py](../src/reservas/domain/models.py): modelos e perfis de usuários.
- [periodo.py](../src/reservas/domain/periodo.py): validações relacionadas aos períodos.
- [errors.py](../src/reservas/domain/errors.py): exceções específicas do domínio.

### Medida observável

- Manter as regras de domínio independentes do framework web e dos mecanismos de persistência.
- Manter o código sem erros identificados pelo Ruff.
- Permitir alterações nas regras de negócio sem modificações desnecessárias em outros módulos.

## 2.3 Confiabilidade

A confiabilidade é importante para garantir que as informações relacionadas às reservas permaneçam consistentes durante a utilização do sistema.

A existência de períodos inválidos ou reservas conflitantes pode comprometer a organização dos espaços e prejudicar os usuários.

Esse atributo foi priorizado em relação à flexibilidade, pois garantir a consistência das reservas é mais importante para o escopo atual do projeto do que permitir diferentes configurações e ambientes de execução.

### Decisão arquitetural

- ADR-0002 — Persistência dos dados (proposto).
- ADR-0005 — Centralização da validação de períodos (proposto).

A validação dos períodos e a utilização de exceções específicas do domínio contribuem para evitar estados inválidos e identificar erros durante as operações.

Evidências no código:

- [periodo.py](../src/reservas/domain/periodo.py).
- [errors.py](../src/reservas/domain/errors.py).

### Medida observável

- Ausência de reservas conflitantes para um mesmo espaço nos cenários de teste.
- Rejeição de operações que apresentem períodos inválidos.
- Preservação das informações das reservas após o reinício da aplicação, caso seja adotado um mecanismo de persistência permanente.

## 2.4 Trade-off arquitetural

Para favorecer a manutenibilidade, foi priorizada a separação das responsabilidades do domínio em diferentes módulos.

Essa organização aumenta a quantidade de arquivos e o esforço inicial de desenvolvimento, uma vez que é necessário definir as responsabilidades de cada módulo e suas relações.

Em contrapartida, essa separação facilita a localização de erros, a alteração das regras de negócio e a evolução do sistema.

Portanto, o trade-off consiste em aceitar uma maior complexidade estrutural inicial em benefício da manutenibilidade do software.

Essa decisão está relacionada ao ADR-0003.

## 2.5 Validação dos atributos

As medidas observáveis apresentadas representam critérios de qualidade que deverão ser verificados durante o desenvolvimento e os testes do sistema.

Os ADRs relacionados deverão ser consolidados conforme as decisões arquiteturais adotadas pelo grupo.
