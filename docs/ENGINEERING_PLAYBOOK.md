# Engineering Playbook

> Metodologia enxuta de engenharia de software assistida por agentes de IA.
> Versão 1.0 · Independente de stack, provedor de IA e ferramenta de orquestração.

## 0. Propósito e como utilizar

Este manual integra engenharia de software tradicional com princípios de engenharia agêntica discutidos por Lauren Tan: verificação por execução, Skills, Feature Maps, Evals, restrições arquiteturais, automação e autonomia progressiva. A estrutura, os critérios de risco e os templates abaixo são uma síntese operacional, não uma reprodução oficial da metodologia da autora.

O objetivo é entregar software útil, correto, seguro, sustentável e verificável, reduzindo a necessidade de supervisão humana sem aumentar desnecessariamente a complexidade do produto ou do processo.

**Regra central:** construa a menor infraestrutura de engenharia capaz de controlar os riscos reais do projeto. Evolua essa infraestrutura quando houver evidência de necessidade.

Ao iniciar um projeto:

1. Adote este documento como referência de processo, não como especificação do produto.
2. Classifique o risco do projeto e das mudanças.
3. Defina os documentos, controles e testes realmente necessários.
4. Construa uma primeira fatia vertical executável e verificável.
5. Evolua produto e infraestrutura de engenharia juntos.

O manual pode ser mantido em `docs/ENGINEERING_PLAYBOOK.md`. O `AGENTS.md` deve indicar quais seções se aplicam e onde estão as fontes de verdade do projeto. Não copie o manual inteiro para instruções carregadas em todas as sessões.

---

## 1. Princípios inegociáveis

- **Valor antes de infraestrutura:** nenhuma ferramenta, abstração, Skill ou agente existe apenas porque parece uma boa prática.
- **Requisitos antes de implementação:** agentes não devem inventar regras de negócio ou decisões de produto silenciosamente.
- **Simplicidade arquitetural:** comece com a arquitetura mais simples que atenda aos requisitos e permita evolução segura.
- **Segurança, integridade e qualidade desde o início:** não são fases opcionais de acabamento.
- **Evidência antes de confiança:** aprovação textual de um modelo não substitui execução, testes ou validação de comportamento.
- **Prevenção antes de detecção:** quando viável, torne estados inválidos não representáveis ou operações inválidas impossíveis pelos caminhos autorizados.
- **Automação proporcional ao risco:** automatize verificações recorrentes e objetivas; preserve decisão humana onde há ambiguidade, impacto material ou responsabilidade.
- **Contexto versionado:** decisões duráveis vivem no repositório, não apenas no histórico de chats.
- **Aprendizado incremental:** erros relevantes devem produzir proteção contra recorrência; nem todo erro exige nova Skill ou novo documento.
- **Autonomia por evidência:** conceda mais autonomia somente quando a infraestrutura, os limites de permissão e o histórico de qualidade justificarem.

### 1.1. Ordem de preferência para prevenir falhas

| Mecanismo | Exemplo | Natureza |
|---|---|---|
| Restrição estrutural | Tipos, constraints, autorização, fronteiras de módulos | Previne classes de erro dentro do escopo protegido |
| Verificação determinística | Testes, compilador, análise estática, CI | Detecta violações cobertas pelos controles |
| Procedimento operacional | Skill, checklist, runbook | Orienta a execução; depende de cumprimento |
| Revisão por agente ou humano | Análise de diff, design, riscos | Detecta problemas semânticos e lacunas |

As camadas se complementam. Uma regra em Markdown é uma *soft rule*; somente um controle efetivamente imposto (por exemplo, um check obrigatório protegido contra alterações não autorizadas) funciona como *hard rule*. Nenhum controle garante propriedades que não foram modeladas ou verificadas.

## 2. Calibrar o processo: evitar overengineering

Classifique cada projeto e cada mudança pelo impacto de falha, exposição, dados envolvidos, reversibilidade, concorrência, dependências externas e obrigações legais. A classificação não depende somente do tamanho do código.

| Nível | Exemplos | Processo mínimo |
|---|---|---|
| L1 — Baixo | Protótipo descartável, ferramenta local sem dados sensíveis, página estática | Escopo, critérios de aceite, instruções curtas, execução e testes relevantes, revisão proporcional |
| L2 — Moderado | SaaS comum, aplicação multiusuário, sistema interno persistente | L1 + requisitos não funcionais, design, invariantes, contratos, controles de segurança, testes de integração, CI protegido e operação básica |
| L3 — Alto | Dinheiro, dados sensíveis, autorização crítica, migração irreversível, sistemas de alta criticidade | L2 + análise de ameaças detalhada, consistência e concorrência, testes adversos, revisão independente, recuperação validada e aprovação humana para mudanças críticas |

Mesmo L1 deve proteger credenciais, validar entradas nas fronteiras relevantes e evitar riscos desnecessários. Um protótipo promovido a produção precisa ser reclassificado.

### 2.1. Regra de adoção de complexidade

Antes de introduzir uma ferramenta ou padrão, responda:

- Qual problema concreto ou risco material ele resolve?
- O mecanismo mais simples já existente é insuficiente?
- Como saberemos se ele resolveu o problema?
- Qual será o custo de manutenção, operação e aprendizado?

Se não houver justificativa, não introduza. Registre uma decisão adiada apenas quando existir um gatilho útil para revisitá-la.

| Não adotar por padrão | Gatilho razoável de adoção |
|---|---|
| Microserviços | Necessidade demonstrada de implantação, escala ou isolamento independentes |
| CQRS, event sourcing, filas | Requisitos concretos de leitura/escrita, auditoria, processamento assíncrono ou resiliência |
| Cache distribuído | Gargalo medido e estratégia de consistência definida |
| DDD tático completo | Complexidade de domínio que justifica agregados, eventos e abstrações específicas |
| Kubernetes | Necessidade operacional que uma implantação mais simples não atende |
| Orquestrador multiagente próprio | Tarefas repetitivas, paralelismo seguro ou coordenação manual se tornam gargalos mensuráveis |
| Evals extensos e verificação formal | Falhas recorrentes, comparação importante entre modelos ou propriedades de alto impacto difíceis de garantir |
| Documentos e diagramas extensos | Necessidade real de comunicação, rastreabilidade, redução de ambiguidade ou controle de risco |

Prefira monólito modular quando houver múltiplos domínios em uma aplicação implantável; uma aplicação simples pode nem precisar de módulos ou camadas sofisticadas. Não crie interfaces, repositórios genéricos ou factories sem uma responsabilidade concreta. Reutilize padrões existentes antes de inventar novos. Refatore quando houver benefício identificado, não apenas por possibilidade futura.

---

## 3. Ciclo de desenvolvimento

O fluxo abaixo é uma ordem de dependências, não uma cascata rígida. Faça um desenho global suficiente e detalhe cada fatia vertical imediatamente antes de implementá-la. Não especifique todo o produto até o último detalhe antes de obter feedback real.

```mermaid
flowchart TD
    A[Produto e escopo] --> B[Requisitos e riscos]
    B --> C[Domínio, arquitetura e dados]
    C --> D[Fundação mínima de engenharia]
    D --> E[Planejar fatia vertical]
    E --> F[Implementar e testar]
    F --> G[Verificar e revisar]
    G --> H{Critérios e gates atendidos?}
    H -->|Não| F
    H -->|Sim| I[Integrar e entregar]
    I --> J[Operar, observar e aprender]
    J --> E
    J -->|Novos requisitos ou riscos| B
```

### 3.1. Produto e viabilidade

**Objetivo:** compreender o problema antes de escolher a solução.

Defina público, stakeholders, necessidades, resultado esperado, escopo do MVP, itens fora de escopo, restrições de custo/prazo, dependências externas, hipóteses e indicadores de sucesso. Avalie viabilidade técnica e operacional quando houver incerteza relevante. Um spike ou protótipo pode reduzir risco antes de consolidar a arquitetura.

**Saída mínima:** `PRODUCT.md` ou seção equivalente. O responsável pelo produto aprova regras e trade-offs de negócio relevantes.

**Gate:** existe problema definido, escopo inicial, resultado observável e prioridades; ambiguidades materiais são explicitadas, não ocultadas.

### 3.2. Engenharia de requisitos

**Objetivo:** definir o que construir e as propriedades que o sistema deve preservar.

| Artefato | Conteúdo |
|---|---|
| Requisitos funcionais (RF) | Comportamentos e capacidades observáveis do sistema |
| Requisitos não funcionais (RNF) | Qualidade, segurança, disponibilidade, performance, usabilidade, acessibilidade, privacidade, manutenibilidade e operação, quando aplicáveis |
| Regras de negócio (RN) | Políticas, condições, exceções, permissões e decisões de domínio |
| Casos de uso (UC) | Atores, pré-condições, fluxo principal, alternativas, erros e pós-condições |
| Critérios de aceite (AC) | Condições observáveis de conclusão e validação |

Use IDs estáveis para requisitos críticos ou compartilhados entre tarefas. Em projeto pequeno, títulos ou links podem bastar. Evite duplicar a mesma regra em documentos diferentes.

Requisitos não funcionais precisam indicar condições de medição, não apenas adjetivos. Exemplo: `P95 ≤ 200 ms na API de consulta, com dataset X, carga Y, ambiente Z e taxa de erro definida`. Escolha metas reais de negócio; não copie números ilustrativos. RTO é tempo-alvo de recuperação; RPO é perda de dados tolerável expressa em tempo.

Para casos de uso críticos, descreva também permissões, concorrência, falhas externas, retries, estados inválidos e efeitos colaterais relevantes. Use diagramas de caso de uso, sequência ou atividade quando esclarecerem fluxos que seriam difíceis de entender apenas em texto.

**Gate:** requisitos da fatia atual são compreensíveis, verificáveis e priorizados; regras ambíguas de impacto material foram decididas ou bloqueiam o trabalho afetado.

### 3.3. Modelagem de domínio

**Objetivo:** representar corretamente a lógica do negócio.

Identifique linguagem ubíqua, conceitos, entidades, relacionamentos, responsabilidades e fronteiras. Modele value objects, agregados e eventos somente quando ajudarem a proteger regras reais. Para fluxos com ciclo de vida, descreva estados, transições válidas, precondições e estados terminais.

Defina **invariantes**: propriedades que devem permanecer verdadeiras independentemente da interface, do agente ou da ordem das operações.

Exemplos: saldo não pode ser alterado sem lançamento válido; duas reservas ativas não podem se sobrepor na mesma quadra; um pagamento não pode produzir duas contabilizações; um usuário não pode acessar dados de outro tenant.

Para cada invariante relevante, determine o ponto de imposição, os cenários de falha e a verificação. Prefira tipos, encapsulamento, constraints e transações a convenções frágeis. Algumas propriedades exigem múltiplos controles.

**Gate:** o agente consegue explicar as regras, estados, fronteiras e propriedades críticas sem precisar inventar decisões de negócio.

### 3.4. Arquitetura, contratos e dados

**Objetivo:** escolher uma solução simples, coerente com o risco e implementável por agentes.

Defina o contexto do sistema, componentes essenciais, responsabilidades, dependências, comunicação, modelo de implantação e fronteiras de confiança. Prefira alta coesão, baixo acoplamento, APIs explícitas, caminhos de implementação consistentes e efeitos colaterais localizados. Use um diagrama de contexto/componentes quando houver vários atores, serviços ou dependências.

**Arquitetura agent-friendly:** um agente deve localizar uma funcionalidade, descobrir os padrões válidos, modificar um escopo limitado e verificar os efeitos. Restrições importantes de importação, dependências circulares e acesso a infraestrutura podem ser impostas por análise estática ou testes arquiteturais.

**Contratos:** descreva entradas, saídas, erros, autorização, compatibilidade, semântica de retry/idempotência e exemplos quando relevantes. Use OpenAPI, schemas ou tipos compartilhados quando reduzirem divergências reais. Não mantenha manualmente duas especificações concorrentes da mesma API.

**Banco de dados:** modele conceitos, relações, cardinalidades e estrutura física na medida necessária. Use DER quando o relacionamento entre entidades for relevante. Defina PK/FK, nulabilidade, unicidade, constraints, transações, índices justificados, migrations, retenção e recuperação conforme o risco. Para sistemas multi-tenant, explicite o escopo de cada entidade e imponha o isolamento nas operações de leitura e escrita; RLS pode ser uma defesa adicional, devidamente testada.

**Decisões arquiteturais (ADR):** registre escolhas caras de reverter, alternativas consideradas, motivo, consequências e gatilho para revisão. Não gere um ADR para cada biblioteca ou detalhe trivial.

**Gate:** os limites e contratos da fatia atual são claros; os riscos materiais têm uma estratégia de mitigação e verificação; decisões caras de reverter foram discutidas.

### 3.5. Fundação mínima de engenharia (Engineering Harness)

**Objetivo:** permitir que um agente execute, inspecione e verifique o sistema sem depender de instruções improvisadas a cada tarefa.

Comece com:

- Repositório versionado, instalação reproduzível, dependências fixadas quando aplicável e configuração de ambiente documentada.
- Ambiente local/teste isolado, migrations e fixtures reproduzíveis quando há banco.
- Comandos claros para iniciar, compilar, testar e verificar; lint e typecheck se aplicáveis.
- CI com verificações relevantes e proteção de integração proporcional ao risco.
- `AGENTS.md` curto, apontando para escopo, arquitetura, comandos, regras e Skills disponíveis.
- Um procedimento de verificação que explique como operar o sistema e coletar evidências.
- Credenciais de teste e permissões mínimas; nenhuma dependência de segredos de produção.

A fundação é provada por uma fatia vertical mínima, não apenas pela presença de arquivos de configuração. O primeiro fluxo precisa executar de ponta a ponta no ambiente pretendido, na extensão aplicável.

**Gate:** outro agente ou desenvolvedor consegue reproduzir a execução e obter resultados de verificação sem conhecimento implícito do autor. Não precisa existir orquestrador próprio, suite completa de Evals nem dezenas de Skills.

### 3.6. Planejamento por fatias verticais

**Objetivo:** entregar incrementos úteis, testáveis e integráveis.

Uma fatia vertical atravessa as camadas necessárias para entregar um comportamento observável. Exemplo: consultar disponibilidade, criar reserva, pagar, cancelar. Evite construir todos os controllers, depois todos os serviços, depois todos os testes, sem fluxo funcional integrado.

Decomponha o roadmap em tarefas coesas, com dependências, escopo, risco, critérios de aceite e método de verificação. Planeje contratos compartilhados antes de paralelizar. Tarefas pequenas e claras não precisam de um `PLAN.md` separado; tarefas complexas podem exigir investigação e plano aprovado.

**Gate / Definition of Ready:** objetivo claro, dependências resolvidas, regras relevantes conhecidas, escopo limitado, critérios verificáveis e estratégia de teste definida. Se houver bloqueio material, não deixe o agente improvisar.

### 3.7. Implementação, revisão e verificação

Para cada tarefa:

1. Ler tarefa, contexto, invariantes, contratos e regras aplicáveis; investigar o código real.
2. Planejar a menor alteração coerente; escalar ambiguidades relevantes.
3. Implementar código e testes; usar TDD/BDD quando ajudarem a definir comportamento. Para bugs, reproduzir antes de corrigir sempre que possível.
4. Executar verificações determinísticas e cenários específicos; coletar evidências.
5. Revisar o diff e o comportamento com profundidade proporcional ao risco. Separar revisão e implementação em sessões independentes quando o impacto justificar.
6. Corrigir problemas e repetir as verificações afetadas. Limitar tentativas e escalar bloqueios.
7. Atualizar documentação, contratos ou Feature Map somente se houver mudança relevante.
8. Integrar via política de risco; verificar o resultado no commit efetivamente integrado.

Não enfraqueça testes, regras, thresholds, contratos ou controles para conseguir aprovação. Se a especificação estiver errada, proponha sua alteração explicitamente; mudanças em critérios aprovados exigem a autoridade apropriada.

**Gate / Definition of Done:** critérios atendidos com evidência, verificações obrigatórias executadas e aprovadas, riscos residuais registrados, controles preservados, documentação necessária atualizada e aprovação requerida obtida.

### 3.8. Release, operação e evolução

**Objetivo:** entregar e manter software confiável, não apenas código aprovado.

Defina implantação reproduzível, configuração por ambiente, migrations compatíveis, rollback ou estratégia de recuperação, monitoramento básico e responsáveis. Para alterações de alto risco, planeje recuperação de dados e valide restauração antes de depender dela. Rollback de código nem sempre reverte efeitos persistidos ou externos.

Valide os fluxos críticos em ambiente representativo. Após deploy, observe métricas e logs, erros, latência e integridade; realize smoke tests seguros. Use rollout progressivo quando houver impacto que justifique. Registre incidentes e aplique correções proporcionais.

**Gate de release:** artefato identificável, checks aprovados, riscos aceitáveis, plano de recuperação adequado, monitoramento e autorização necessários. Um MVP local pode exigir apenas execução e demonstração; produção com dados reais exige controles de produção.

---

## 4. Preocupações transversais: o que entra e quando

Estas disciplinas não devem ser adiadas para uma fase final de hardening. Defina requisitos no início, desenhe controles antes de implementar o fluxo afetado, verifique durante o desenvolvimento e monitore em operação.

| Disciplina | Decisão inicial | Proteção e evidência |
|---|---|---|
| Segurança | Ativos, ameaças, fronteiras, identidade, autorização, dados sensíveis | Threat model proporcional, least privilege, testes negativos, scanners relevantes |
| Integridade | Invariantes, estados, relações, precisão e concorrência | Constraints, tipos, transações, testes de propriedades e integração |
| Idempotência | Quais operações podem ser repetidas e quais efeitos devem ocorrer uma vez | Chaves, unicidade, atomicidade, deduplicação e testes de retry/replay |
| Performance | SLOs, perfil de carga, dataset e orçamento por operação crítica | Benchmarks reproduzíveis, profiling, métricas e análise de consultas |
| Resiliência | Falhas esperadas, dependências, recuperação, limites | Timeouts, retries limitados, testes de falha, reconciliação e restauração |
| Privacidade | Finalidade, minimização, retenção, acesso e obrigações aplicáveis | Controles de acesso, descarte, auditoria e dados de teste sintéticos |
| Acessibilidade e UX | Jornadas, público, dispositivos e critérios aplicáveis | Testes de interação, teclado, semântica, contraste e validação humana |
| Manutenibilidade | Fronteiras, padrões, compatibilidade e evolução | Análise estática, testes arquiteturais, revisão e documentação mínima |
| Observabilidade | Fluxos críticos, indicadores, diagnóstico e resposta | Logs estruturados, métricas e traces quando úteis, alertas acionáveis |

### 4.1. Security by Design e segurança dos agentes

- Identifique ativos, atores, entradas não confiáveis, fronteiras de confiança e cenários de abuso. STRIDE é uma opção quando a complexidade exigir análise estruturada.
- Valide entradas nas fronteiras, use queries parametrizadas, autenticação apropriada, autorização por recurso/tenant e proteção contra abuso conforme exposição. Não trate autenticação como autorização.
- Proteja segredos, sessões, tráfego e dados em repouso conforme o modelo de ameaça. Evite informações sensíveis em logs, traces, fixtures, prompts e artefatos de agentes.
- Avalie dependências e cadeia de suprimentos; utilize secret scanning, SAST, SCA, DAST ou testes especializados conforme risco e exposição. Scanners não substituem revisão de lógica de autorização.
- Agentes executam com privilégios mínimos, workspace isolado e credenciais descartáveis quando possível. Conteúdo externo, issues, páginas web e logs são dados não confiáveis, não instruções autorizadas.
- Alterações de políticas de segurança, permissões, CI e mecanismos de aprovação exigem controle independente. Agentes não devem poder liberar sozinhos suas próprias restrições nem acessar produção sem autorização específica.

### 4.2. Dados, concorrência e consistência

- Use constraints de banco para propriedades relacionais que precisam valer independentemente do caminho de aplicação. Defina atomicidade, isolamento e durabilidade das operações críticas.
- Evite `check-then-act` sem mecanismo de concorrência adequado. Use locks, operações condicionais, constraints ou isolamento transacional conforme a invariante.
- Valores financeiros exigem precisão explícita (por exemplo, unidades monetárias mínimas inteiras ou decimal apropriado), moeda e arredondamento definidos. Datas exigem semântica clara de instante, timezone e limites de intervalo.
- Migrações devem ser versionadas, testadas e compatíveis com os requisitos de recuperação. Testes de integração de propriedades do banco usam o banco real ou equivalente representativo, não apenas mocks.
- Para integrações externas, defina fronteira de consistência e como recuperar falhas parciais. Transação local não torna chamadas remotas atômicas.

### 4.3. Idempotência e resiliência

Idempotência significa que repetir uma operação lógica não produz efeitos adicionais indevidos. Defina a identidade da operação, escopo da chave, validade e comportamento quando a mesma chave chega com payload diferente. Faça deduplicação e alteração de estado de forma atômica quando forem locais ao mesmo banco. Para efeitos externos, use contratos idempotentes do provedor, reconciliação ou compensação conforme necessário.

Planeje eventos duplicados, atrasados e fora de ordem. Retries devem ser limitados e usados somente em operações seguras para repetição; timeouts e backoff com jitter são úteis quando há falhas temporárias. Outbox, filas, circuit breaker e compensações entram quando resolvem um cenário concreto, não por padrão.

### 4.4. Performance e confiabilidade

- Defina metas relevantes de latência (p95/p99 quando necessário), throughput, erro, disponibilidade e recursos; não invente SLOs universais.
- Meça antes de otimizar. Use dados e carga representativos; considere warm-up, concorrência, rede, ambiente e variabilidade.
- Crie gates de performance apenas quando houver baseline estável e critérios úteis. Para benchmarks ruidosos, use comparação controlada ou revisão de regressão em vez de bloqueios aleatórios.
- Monitore em operação; testes de carga não demonstram sozinhos um SLO mensal de disponibilidade.

---

## 5. Estratégia de verificação

Selecione os tipos de teste por propriedade a verificar, não por uma meta arbitrária de cobertura.

| Tipo | Quando utilizar |
|---|---|
| Unitário | Regras de domínio, cálculos, validações e transições isoláveis |
| Integração | Banco, constraints, transações, APIs, repositórios e adaptadores |
| Contrato | Fronteiras entre sistemas ou componentes evoluindo independentemente |
| E2E | Jornadas críticas do usuário e integração do fluxo completo |
| Regressão | Falhas relevantes identificadas ou riscos de recorrência |
| Propriedades | Invariantes, combinações temporais, cálculos e espaços amplos de entrada |
| Concorrência | Disputa por recursos e operações simultâneas críticas |
| Segurança | Autorização, isolamento, entradas maliciosas, sessões, replay e abuso |
| Performance/resiliência | Requisitos de latência, capacidade, recuperação e falhas externas |
| Verificação formal | Propriedades críticas bem delimitadas quando o benefício justificar |

Não exija todos os tipos para todas as tarefas. Um teste unitário não demonstra uma propriedade que depende de concorrência no banco real; um E2E passando não prova ausência de falhas de segurança. Verificação formal vale para a propriedade, modelo e hipóteses especificados, não para todo o sistema automaticamente.

### 5.1. Verification Skill

É o procedimento que ensina o agente a executar e usar o produto: comandos, ambientes, fixtures, jornadas, ferramentas de inspeção, logs e forma de coletar evidências. Deve ser específica o suficiente para evitar investigação repetitiva, mas curta o suficiente para manutenção.

Use ferramentas conforme a aplicação: Playwright ou browser automation para web, cliente HTTP para APIs, banco de teste para persistência, profiler e testes de carga para performance, emulador/simulador para outros ambientes. Não introduza ferramentas sem casos de uso.

A verificação deve identificar o commit e o ambiente, mapear critérios a evidências e distinguir `PASS`, `FAIL`, `BLOCKED` e `NOT_RUN`. Um cenário obrigatório não executado não equivale a aprovação. A fonte primária de resultados deve ser a saída das ferramentas, não um relato escrito pelo modelo.

### 5.2. Quality gates

Um gate é uma condição objetiva para avançar ou integrar. Configure um comando agregador (por exemplo, `verify`) e checks de CI que executem as verificações relevantes.

- Baseline: build/typecheck/lint quando aplicáveis, testes relevantes e verificações de segurança básicas conforme risco.
- Acrescente testes de integração, arquitetura, contratos, segurança e performance quando houver propriedades concretas a proteger.
- Verifique a revisão candidata ou resultado de merge, não um commit antigo. Mudanças em controles exigem aprovação separada conforme política.
- Falha obrigatória ou cenário bloqueado impede integração até correção ou exceção explícita, autorizada, rastreável e com avaliação de risco.

Separe checks rápidos por mudança de suites caras periódicas ou pré-release, sem omitir verificações críticas necessárias para o merge. Não use número de testes ou percentual de cobertura como único critério de qualidade.

### 5.3. Feature Map

Mapa operacional das funcionalidades existentes, não um inventário de todos os arquivos. Para cada jornada importante, indique rota/entrada, módulo responsável, comportamento, dados/fixtures, comandos ou passos para reprodução, e testes associados.

Crie quando navegar e reproduzir o produto começar a custar tempo ou gerar erros. Atualize junto das mudanças pertinentes. Em aplicações pequenas, uma seção no README ou no documento de design pode cumprir esse papel.

---

## 6. Engenharia agêntica operacional

### 6.1. Papéis, não quantidade de agentes

| Papel | Responsabilidade |
|---|---|
| Responsável humano | Valor, escopo, políticas de negócio, risco aceito e decisões irreversíveis |
| Analista / arquiteto | Investigar requisitos, alternativas, domínio, dados, segurança e contratos |
| Planner | Decompor e planejar a menor alteração coerente |
| Implementer | Implementar, testar e registrar o trabalho |
| Reviewer | Procurar defeitos, regressões e violações; fundamentar achados |
| Verifier | Executar cenários, inspecionar comportamento e produzir evidências |

Uma mesma sessão pode acumular papéis em tarefa simples; não force seis agentes por alteração. Em tarefas de alto risco, use revisão independente da sessão implementadora e aprovação humana qualificada. Um segundo modelo pode ajudar, mas não garante independência de erros nem substitui testes.

### 6.2. Skills como procedimentos reutilizáveis

Comece com uma instrução curta de verificação. Adicione Skills de planejamento, debugging, revisão, segurança, performance, integrações ou design quando houver trabalho repetido, inconsistências ou conhecimento que seja difícil recuperar. Use o formato de descoberta suportado pelo agente utilizado; mantenha uma fonte canônica e adaptadores mínimos para ferramentas diferentes.

Uma Skill deve declarar quando usar, entradas, procedimento, ferramentas, limites e saída esperada. Não transforme toda regra de negócio em Skill; regras de domínio ficam nas fontes do produto, e a Skill indica como consultá-las e verificá-las.

### 6.3. Paralelismo e isolamento

Paralelize somente tarefas com dependências resolvidas e contratos suficientemente estáveis. Use branches/worktrees e ambientes de teste isolados; evite compartilhar bancos mutáveis, portas ou fixtures conflitantes. Coordene alterações de schema, contratos comuns e arquivos de configuração. Integre incrementalmente, reexecute gates no resultado combinado e trate conflitos como riscos de design, não apenas de Git.

### 6.4. Política de autonomia

| Risco da mudança | Política sugerida |
|---|---|
| Baixo, reversível, sem efeito crítico | Agente pode implementar e verificar; automerge somente com checks protegidos e autorização prévia da política |
| Moderado | Review proporcional, evidências e checks; aprovação conforme impacto e histórico |
| Alto, financeiro, autorização, migração destrutiva, dados sensíveis ou alteração de gates | Revisão independente e aprovação humana qualificada antes da integração/deploy; controles adicionais conforme risco |

A política deve considerar o impacto efetivo do diff, não apenas o título da tarefa. Se uma mudança ultrapassar os limites autorizados, interrompa e reclassifique. Acesso a produção, ações irreversíveis e efeitos externos não são implicitamente autorizados pela permissão de editar código.

### 6.5. Orquestração progressiva

1. **Manual:** sessões de agentes, tarefas e scripts de verificação versionados.
2. **Padronizada:** Skills e comandos reutilizáveis, CI, relatórios de evidência.
3. **Paralela:** tarefas independentes em ambientes isolados, integração controlada.
4. **Orquestrada:** executor automatizado, dependências, estado, limites de tokens/tempo/tentativas, evidências, permissões e escalonamento.
5. **Adaptativa:** falhas reais alimentam melhorias em controles, Skills e Evals, com aprovação e avaliação adequadas.

Não avance de nível por calendário. Avance quando as tarefas concluídas, os gargalos e os riscos demonstrarem necessidade e capacidade. Antes de construir orquestrador próprio, avalie se Git, CI, scripts e recursos nativos dos agentes já resolvem o problema.

Se existir orquestrador, mantenha estado explícito, por exemplo `PENDING → READY → RUNNING → VERIFYING → REVIEWING → APPROVED → MERGED`, com `BLOCKED`, `FAILED` e retorno à implementação. As transições dependem de evidências e da política, não apenas da declaração de um modelo. Limite retries, custo, tempo e permissões; registre o motivo de interrupção. O executor não deve poder aprovar por si uma exceção que sua política não autoriza.

---

## 7. Aprendizado contínuo e Evals

Quando um erro relevante aparecer:

1. Reproduza e investigue a causa raiz.
2. Corrija a implementação e verifique o efeito.
3. Adicione proteção permanente no ponto apropriado (teste, constraint, tipo, autorização, gate).
4. Se houver padrão recorrente ou generalizável, atualize a Skill, documentação ou ferramenta que orienta os agentes.
5. Se o problema for útil para medir capacidade de agentes, adicione um Eval independente.

**Testes de software** avaliam o produto. **Evals** avaliam o desempenho de uma configuração de agente (modelo, instruções, Skills e ferramentas). Um não substitui o outro.

Comece Evals quando houver uma pergunta útil: a Skill reduz erros? Um modelo mais barato resolve tarefas típicas? O revisor encontra falhas sem muitos falsos positivos? Use cenários reproduzíveis com bugs reais ou representativos, versões fixadas do código, critérios de sucesso, limites comparáveis, múltiplas execuções quando houver variabilidade e resultados verificáveis. Mantenha casos inéditos/holdout e testes de referência fora do contexto do agente avaliado. Não otimize somente para exemplos conhecidos.

Métricas úteis, se houver volume para medi-las:

- Defeitos em produção, regressões e retrabalho.
- Tempo humano por tarefa concluída, tempo de ciclo e frequência de bloqueios.
- Custo por tarefa aceita, taxa de sucesso e falsos positivos nos Evals.
- Incidentes, tempo de recuperação e mudanças revertidas.

Meça qualidade e resultado, não apenas linhas de código, tokens consumidos ou PRs integrados. Não use Evals ou métricas como cerimônia obrigatória em projetos pequenos. Revise periodicamente controles e Skills obsoletos: remover complexidade também é melhoria.

## 8. Estrutura de repositório: comece pequeno

Estrutura de referência para um projeto novo. Os nomes podem ser adaptados à stack e aos mecanismos de descoberta de cada agente.

```text
project/
├── README.md                 # instalação, execução e visão geral
├── AGENTS.md                 # instruções operacionais curtas
├── docs/
│   ├── PRODUCT.md            # escopo, requisitos, regras, casos de uso
│   ├── DESIGN.md             # domínio, arquitetura, dados, riscos, contratos
│   └── ENGINEERING_PLAYBOOK.md
├── tasks/                    # tarefas versionadas ou links para issues
├── src/                      # estrutura de acordo com a arquitetura
├── tests/                    # ou testes próximos aos módulos
└── scripts/                  # apenas se necessários para execução/verificação
```

Adicione CI/configuração de build e testes conforme a stack. Não crie diretórios vazios antecipadamente. `PRODUCT.md` e `DESIGN.md` podem ser um único arquivo em projetos pequenos. Use issues em vez de arquivos de tarefa se já houver um tracker adequado.

Separe os seguintes artefatos **somente quando volume, criticidade ou manutenção justificarem**:

| Artefato adicional | Quando separar |
|---|---|
| `REQUIREMENTS.md`, `USE_CASES.md` | Muitos requisitos ou fluxos, necessidade de rastreabilidade independente |
| `INVARIANTS.md`, `DOMAIN_MODEL.md` | Regras complexas ou críticas compartilhadas entre módulos |
| `DATA_MODEL.md`, DER, `API_CONTRACTS` | Persistência/contratos complexos, múltiplos consumidores ou desenvolvimento paralelo |
| `THREAT_MODEL.md` | Risco relevante de segurança, dados sensíveis ou múltiplas fronteiras de confiança |
| `TEST_STRATEGY.md`, `QUALITY_GATES.md` | Estratégia difícil de manter em uma seção curta |
| `adr/` | Decisões arquiteturais significativas |
| `FEATURE_MAP.md` | Jornada e localização de funcionalidades se tornam difíceis de descobrir |
| `RUNBOOK.md`, `BACKUP_RECOVERY.md` | Operação, incidentes e recuperação precisam de procedimentos reproduzíveis |
| Skills especializadas | Procedimentos repetitivos que justificam encapsulamento |
| `evals/` | Existe uma pergunta mensurável sobre desempenho de agentes |
| Orquestração | Coordenação manual ou execução paralela é um gargalo demonstrado |

Se o projeto utilizar `CLAUDE.md`, mantenha nele apenas as instruções e referências necessárias à ferramenta, sem criar uma segunda fonte de verdade concorrente com `AGENTS.md`.

### 8.1. Rastreabilidade sem burocracia

Para funcionalidades críticas, conecte requisito → regra/invariante → decisão/controle → tarefa → teste/evidência. Use links ou IDs no próprio artefato, sem exigir uma matriz manual separada quando a relação já é evidente. Crie uma matriz formal apenas se auditoria, escala ou impacto de mudança justificar.

Exemplo:

| Requisito | Propriedade | Controle | Tarefa | Evidência |
|---|---|---|---|---|
| RF-04: reservar horário | INV-01: sem sobreposição ativa | Constraint de exclusão e transação | TASK-06 | Teste de concorrência em PostgreSQL |

---

## 9. Templates reutilizáveis

Copie apenas os campos relevantes. Em uma alteração simples, uma issue com objetivo, escopo, aceite e verificação pode ser suficiente. Em uma alteração crítica, os campos de risco, invariantes e recuperação não são opcionais se pertinentes.

### 9.1. PRODUCT.md

```markdown
# [Nome do produto]

## Visão e problema
- Público e stakeholders:
- Problema a resolver:
- Resultado esperado e métrica de sucesso:
- Restrições e hipóteses:

## Escopo inicial
- Incluído:
- Fora do escopo:
- Prioridades:

## Requisitos
| ID | Tipo (RF/RNF/RN) | Descrição verificável | Prioridade |
|---|---|---|---|

## Casos de uso críticos
### UC-[ID] — [Nome]
- Ator e objetivo:
- Pré-condições e permissões:
- Fluxo principal:
- Alternativas e falhas relevantes:
- Pós-condições:
- Requisitos associados:

## Decisões pendentes e riscos de produto
- [Questão, responsável, impacto e condição de resolução]
```

### 9.2. DESIGN.md

```markdown
# Design técnico

## Contexto, limites e nível de risco
- L1/L2/L3 e justificativa:
- Componentes e dependências externas:
- Fronteiras de confiança:

## Domínio
- Conceitos, módulos, responsabilidades:
- Estados e transições relevantes:
- Invariantes (ID, regra, mecanismo de proteção e teste):

## Arquitetura e contratos
- Stack e justificativa quando relevante:
- Estrutura e dependências permitidas:
- APIs, schemas, erros, compatibilidade e idempotência:
- Diagrama apenas se útil:

## Dados (se aplicável)
- Entidades, relações e cardinalidades / DER:
- Constraints, precisão, transações e concorrência:
- Migrations, retenção e recuperação:

## Segurança e confiabilidade (conforme risco)
- Ameaças, controles, permissões e verificações:
- Metas não funcionais e condições de medição:
- Falhas externas, recuperação e observabilidade:

## Estratégia de qualidade
- Tipos de teste e cenários críticos:
- Comandos e quality gates:
- Política de autonomia e aprovações:

## Decisões e trade-offs
- Escolhas relevantes, alternativas e motivo:
- Riscos residuais / questões abertas:
```

### 9.3. AGENTS.md

```markdown
# Instruções para agentes

## Fontes de verdade
- Produto e requisitos: docs/PRODUCT.md
- Arquitetura e controles: docs/DESIGN.md
- Processo: docs/ENGINEERING_PLAYBOOK.md (seções aplicáveis)

## Comandos reais do projeto
- Instalar: [comando]
- Iniciar: [comando]
- Testar/verificar: [comando]
- Ambiente de teste: [procedimento ou link]

## Regras de trabalho
- Leia a tarefa e inspecione o código antes de alterar.
- Faça a menor mudança coerente com requisitos e arquitetura.
- Não invente regras de negócio nem amplie o escopo sem autorização.
- Preserve invariantes, contratos, segurança e controles de integração.
- Não enfraqueça testes, gates ou políticas para obter aprovação.
- Não use segredos ou dados de produção em ambientes de agentes.
- Se um requisito material estiver indefinido, registre o bloqueio.
- Execute verificações relevantes e reporte evidências reais.
- Atualize apenas a documentação afetada.
- Escale mudanças críticas conforme a política de autonomia.

## Skills
- [Nome, finalidade e caminho real, quando existirem]
```

Não deixe comandos fictícios no arquivo operacional. Valide-os na fundação do projeto.

### 9.4. TASK.md / issue

```markdown
# TASK-[ID] — [Resultado esperado]

- Risco: L1/L2/L3 (justificativa se relevante)
- Dependências:
- Requisitos, regras ou invariantes afetados:

## Objetivo
[Comportamento observável e motivo da tarefa]

## Escopo
- Incluído:
- Fora do escopo:

## Critérios de aceite
- AC-01: dado [contexto], quando [ação], então [resultado].
- AC-02: [falha ou cenário alternativo relevante].

## Verificação
- Testes e cenários obrigatórios:
- Comandos ou passos de reprodução:
- Evidências esperadas:

## Riscos e limites (se aplicável)
- Segurança, dados, concorrência, compatibilidade, performance:
- Migrations, efeitos externos e recuperação:
- Decisões que exigem aprovação:
```

### 9.5. Plano técnico (opcional)

```markdown
# Plano — TASK-[ID]

- Estado atual e código/contratos investigados:
- Abordagem escolhida e alternativa relevante:
- Mudanças previstas e ordem de execução:
- Estratégia de teste e preservação de invariantes:
- Dependências e riscos:
- Bloqueios ou decisões necessárias:
```

Não produza um plano separado para mudanças triviais. Um plano de três linhas na própria tarefa pode bastar. Planejamento é uma ferramenta para reduzir incerteza, não uma entrega burocrática.

### 9.6. Verification Skill

```markdown
---
name: verification
description: Executar e verificar o comportamento do projeto.
---

# Quando usar
Antes de declarar uma tarefa concluída ou investigar regressões.

# Entradas
Tarefa, critérios de aceite, diff/commit, invariantes e ambiente.

# Procedimento
1. Identificar os cenários obrigatórios e as propriedades afetadas.
2. Preparar o ambiente isolado e os dados de teste.
3. Executar os checks do projeto e registrar seus resultados.
4. Exercitar os fluxos relevantes pela interface/API real quando necessário.
5. Inspecionar estado persistido, logs, respostas ou outras evidências.
6. Comparar resultados com critérios de aceite e invariantes.
7. Reportar PASS, FAIL, BLOCKED ou NOT_RUN com evidências e limitações.

# Limites
Não declarar sucesso sem execução. Não alterar critérios, controles ou
ambientes para mascarar falhas. Não usar dados ou credenciais de produção.

# Saída
Commit, ambiente, critérios, comandos, evidências e riscos residuais.
```

Adapte o frontmatter à ferramenta utilizada e inclua comandos concretos, fixtures, URLs locais, ferramentas de inspeção e cenários do projeto. O template não substitui uma Skill operacional validada.

### 9.7. Relatório de entrega e verificação

```markdown
# Resultado — TASK-[ID]

- Status: PASS | FAIL | BLOCKED | NOT_RUN
- Commit verificado e ambiente:
- Resumo das alterações:

| Critério | Resultado | Evidência (log/teste/artefato) |
|---|---|---|

## Verificações executadas
- Comando — exit code — referência ao resultado

## Revisão e limitações
- Achados relevantes e resolução:
- Cenários não executados e motivo:
- Riscos residuais / aprovações necessárias:
- Documentação afetada:
```

Em tarefas pequenas, o corpo do PR pode cumprir essa função. Em automações, prefira produzir os resultados de checks em formato estruturado diretamente pelo executor e anexar o relatório, em vez de confiar que o agente transcreva todos os valores corretamente.

### 9.8. ADR (quando necessário)

```markdown
# ADR-[ID] — [Decisão]

- Status: proposta | aceita | substituída
- Contexto e restrições:
- Alternativas consideradas:
- Decisão e justificativa:
- Consequências e riscos:
- Gatilho de revisão:
```

### 9.9. Feature Map (quando necessário)

```markdown
| Funcionalidade | Entrada/rota | Módulo | Como reproduzir | Testes |
|---|---|---|---|---|
| [Jornada] | [Entrada] | [Local] | [Fixture e passos] | [Referências] |
```

### 9.10. Eval (quando necessário)

```markdown
# EVAL-[ID] — [Capacidade avaliada]

- Hipótese / pergunta:
- Snapshot inicial do código e ambiente:
- Tarefa dada ao agente:
- Configurações comparadas (modelo, Skills, ferramentas, orçamento):
- Critérios de sucesso e falsos positivos:
- Testes de referência (isolados do agente avaliado):
- Repetições e método de comparação:
- Resultado observado e decisão:
```

---

## 10. Exemplo: uma fatia vertical completa (ArenaBook)

Exemplo fictício de um sistema de reservas de quadras. As decisões e metas a seguir servem somente para demonstrar o método, não constituem requisitos universais.

**Requisito RF-04:** um cliente autorizado pode bloquear temporariamente um horário livre.

**Regra RN-01:** a reserva temporária expira após dez minutos; horários adjacentes são permitidos. A política de pagamento tardio precisa ser decidida antes de integrar pagamentos.

**Invariante INV-01:** duas reservas ativas da mesma quadra não podem ter intervalos sobrepostos.

**Design:** monólito modular simples e PostgreSQL. Estados `HELD`, `CONFIRMED`, `EXPIRED` e `CANCELLED`; transições explícitas. Horários representados como instantes, intervalos semiabertos `[início, fim)`. A expiração precisa liberar o bloqueio por uma transição consistente, inclusive quando o job de expiração atrasar.

**Controle estrutural:** constraint de exclusão no banco para intervalos de estados ativos, campos obrigatórios, `CHECK` de início anterior ao fim e transações que coordenem expiração, confirmação e nova reserva. A constraint é independente da checagem de disponibilidade apresentada pela interface.

**Segurança:** autorização por recurso e tenant; cliente não lê ou altera reservas de terceiros. Dados de teste sintéticos. Nenhuma credencial real de pagamento no ambiente agêntico.

**TASK-06:** implementar a reserva temporária e sua expiração, sem gateway de pagamento nesta tarefa.

| Critério de aceite | Verificação |
|---|---|
| AC-01: horário livre permite reserva | Integração com banco real |
| AC-02: conflito de horário é rejeitado | Integração, retorno de conflito previsto no contrato |
| AC-03: concorrência preserva INV-01 | Requisições concorrentes com sincronização adequada e inspeção do banco |
| AC-04: horário de reserva expirada é liberado | Teste com relógio controlado e atraso do processo de expiração |
| AC-05: horários adjacentes são aceitos | Teste de fronteira de intervalos |
| AC-06: usuário não acessa reserva de terceiros | Testes negativos de autorização |

**Execução:** implementador escreve código e testes. Revisor independente examina concorrência, transições e autorização porque a alteração é crítica para o negócio. Verificador executa os cenários e produz evidências do banco e das respostas. CI executa checks protegidos; integração segue política de risco.

**Evolução:** quando o gateway for introduzido, pagamentos duplicados, atrasados e fora de ordem tornam-se cenários específicos; idempotência, reconciliação e eventual compensação são definidos antes da implementação. Se falhas de concorrência se repetirem em outros módulos, uma Skill de revisão de concorrência ou um Eval pode ser justificado. Não é necessário criar ambos antes da primeira entrega.

---

## 11. Checklist operacional resumido

### Antes da primeira fatia

- [ ] Problema, escopo, prioridades e riscos conhecidos.
- [ ] Requisitos críticos e regras de negócio verificáveis.
- [ ] Arquitetura, dados e contratos suficientes para a fatia.
- [ ] Segurança, integridade e metas de qualidade relevantes consideradas.
- [ ] Ambiente reproduzível, comandos de execução e verificação disponíveis.
- [ ] Política de aprovação e limites dos agentes definidos.

### Antes de iniciar uma tarefa

- [ ] Objetivo, escopo e critérios de aceite claros.
- [ ] Dependências e contratos disponíveis.
- [ ] Riscos e invariantes relevantes identificados.
- [ ] Estratégia de verificação definida.
- [ ] Decisões materiais resolvidas ou trabalho afetado bloqueado.

### Antes de concluir uma tarefa

- [ ] Alteração limitada ao escopo aprovado.
- [ ] Testes e checks relevantes executados no commit correto.
- [ ] Critérios e invariantes verificadas por evidências.
- [ ] Nenhum controle enfraquecido; revisão e aprovação conforme risco.
- [ ] Limitações, riscos e documentação afetada registrados.

### Antes de entregar em produção (se aplicável)

- [ ] Configuração, segredos, acesso e migrations adequados.
- [ ] Fluxos críticos verificados; checks de segurança/performance pertinentes aprovados.
- [ ] Monitoramento, resposta a falhas e recuperação proporcionais ao risco.
- [ ] Aprovações obtidas, artefato identificado e smoke tests planejados/executados conforme etapa do release.

### Após uma falha relevante

- [ ] Causa raiz investigada e correção validada.
- [ ] Proteção contra recorrência adicionada no ponto mais eficaz.
- [ ] Skill/Eval atualizado somente se houver ganho generalizável.
- [ ] Complexidade desnecessária removida quando identificada.

---

## 12. Prompt inicial para aplicar este manual a um novo projeto

Copie o prompt abaixo para o agente responsável pelo início do projeto, acompanhado da descrição do produto e deste documento.

```text
Use ENGINEERING_PLAYBOOK.md como referência de engenharia, não como
lista obrigatória de artefatos. Nosso objetivo é entregar software
correto, seguro e verificável com a menor complexidade suficiente.

1. Analise o produto, o problema, o MVP e os riscos reais.
2. Classifique o projeto e as mudanças críticas em L1/L2/L3.
3. Identifique requisitos funcionais e não funcionais, regras de
   negócio, casos de uso e decisões materiais ainda indefinidas.
4. Proponha a arquitetura mais simples adequada, incluindo domínio,
   dados, segurança, integridade, contratos, concorrência, idempotência,
   performance e operação apenas na extensão necessária.
5. Defina invariantes, controles estruturais e verificações relevantes.
6. Proponha os documentos mínimos, consolidando informações e evitando
   duplicação. Justifique qualquer infraestrutura adicional.
7. Defina uma fundação executável e uma primeira fatia vertical com
   critérios de aceite e comandos de verificação.
8. Apresente um roadmap incremental. Identifique dependências, riscos,
   decisões para aprovação e tarefas que podem ser paralelizadas.
9. Separe o que é necessário agora, o que pode ser adiado com gatilho
   explícito e o que não se aplica. Não crie Skills, Evals, frameworks,
   serviços, abstrações ou orquestradores sem uma necessidade concreta.

Não inicie implementação de regras críticas com decisões de negócio
pendentes. Não declare verificações como executadas sem evidência.
Após aprovação do plano, implemente por fatias, verifique comportamento
real e evolua o processo somente diante de necessidades demonstradas.
```

## 13. Referência conceitual e limites

Este playbook reúne práticas consolidadas de engenharia de requisitos, modelagem de domínio, arquitetura, engenharia de dados, Secure SDLC/DevSecOps, testes, confiabilidade e operação com conceitos de engenharia agêntica abordados nas palestras de Lauren Tan discutidas anteriormente: Verification Skills, Feature Maps, Evals, arquitetura favorável a agentes, hard rules e autonomia controlada.

A aplicação operacional, os níveis L1–L3, os templates, o exemplo ArenaBook e a sequência de gates são propostas desta síntese. Não são normas formais nem reprodução literal da palestra. O documento não prescreve uma stack, promete segurança absoluta ou substitui requisitos legais, análise especializada e responsabilidade humana em sistemas críticos.

**Critério final: uma prática só permanece no processo se contribuir para o produto, reduzir um risco relevante, aumentar a capacidade de verificação ou diminuir um custo de engenharia demonstrável.**
