# PeopleOps — HR Automation & Analytics

> Escopo do MVP, requisitos, design técnico e plano de entrega · v0.1 · 15/12/2026
> Status das decisões D-01 a D-06: aprovadas pelo responsável nesta execução. Consulte TASK.md para o estado das entregas.
> Referência de processo: `docs/ENGINEERING_PLAYBOOK.md`, v1.0 (arquivo fornecido pelo responsável).

## 1. Produto, problema e objetivo

PeopleOps é uma ferramenta local de portfólio que automatiza a consolidação de registros de jornada enviados por filiais fictícias a uma equipe de RH. Substitui, no cenário demonstrativo, a consolidação manual de planilhas por um fluxo reproduzível de importação, validação, persistência, análise e exportação.

**Usuário primário:** analista de RH que recebe arquivos padronizados e precisa conferir a qualidade dos dados e produzir indicadores. **Stakeholders secundários:** gestor de RH que consulta os resultados e avaliador técnico que deseja reproduzir a solução.

**Objetivo profissional:** demonstrar capacidade prática em Python, SQL, Excel, automação, análise de dados e documentação, com aderência à função de Analista de Implantação em RH Júnior. O projeto é independente, não oficial da CLAMED e não reproduz seus processos internos.

**Resultado observável:** a partir de arquivos sintéticos, o analista importa dados, identifica registros inválidos e duplicados, consulta indicadores por período e filial e exporta um relatório conciliável com o banco. Um terceiro consegue executar a demonstração com as instruções do README, sem serviços externos ou credenciais.

### 1.1 Critérios de sucesso

- Importar uma fixture com resultados esperados conhecidos; conferir contagens e totais exatos contra valores calculados independentemente.
- Reimportar arquivos e registros já processados sem aumentar os totais indevidamente.
- Identificar conflitos e dados inválidos com motivo verificável, sem perder registros válidos ou sobrescrever fatos existentes.
- Produzir relatório Excel e dashboard consistentes com as consultas SQL, usando os mesmos filtros.
- Executar testes unitários, integração com SQLite real e smoke test da jornada principal em ambiente limpo.
- O autor consegue explicar e modificar uma validação Python e uma consulta SQL sem depender do agente para a explicação.

Não serão alegados ganhos reais de produtividade, redução de custos ou resultados de RH sem medição. Uma comparação de esforço manual versus automatizado em cenário sintético poderá ser registrada após a implementação.

### 1.2 Risco e restrições

**L1 — baixo**, conforme §2 do playbook: execução local, um operador, dados exclusivamente sintéticos, operações reversíveis e sem efeitos externos. Embora o tema seja RH, não serão tratados dados reais de colaboradores, pagamentos ou decisões de emprego.

O uso de dados pessoais reais, publicação de uma interface de upload aberta, múltiplos usuários ou adoção operacional exigirá reclassificação antes de qualquer implementação afetada. Persistência e integridade justificam alguns controles de L2 (constraints, transações e testes de integração), mas não uma infraestrutura completa de produção.

Restrições: sem serviços pagos, sem dependência de APIs, sem infraestrutura distribuída. A prioridade é um projeto pequeno, legível, executável e explicável pelo autor; não uma plataforma completa de gestão de pessoas.

## 2. Escopo do MVP

| Prioridade | Incluído |
|---|---|
| P0 — núcleo | Cadastro de referência por seed sintético; importação CSV; validação e deduplicação; persistência SQLite; relatório de importação; consultas SQL de indicadores. |
| P0 — entrega demonstrável | Importação XLSX; dashboard Streamlit com filtros; exportação XLSX; README, dados de exemplo, testes e CI. |
| P1 — somente após MVP | Comparativo de tempo de processamento e documentação visual adicional. |

**Fora do escopo:** autenticação, gestão de permissões, CRUD administrativo completo, folha de pagamento, cálculo legal de jornada, banco de horas, férias, turnover, reconhecimento biométrico, integração com sistemas reais, notificações, tarefas em background, API REST, agentes de IA dentro do produto, publicação como SaaS, Docker obrigatório, PostgreSQL, microsserviços e orquestração de agentes.

A automatização acontece quando o analista inicia uma importação; não há promessa de captura automática de arquivos de e-mail ou pastas externas.

## 3. Requisitos funcionais e não funcionais

### 3.1 Requisitos funcionais

| ID | Comportamento verificável | Prioridade |
|---|---|---|
| RF-01 | Inicializar SQLite e popular filiais e colaboradores fictícios de forma reproduzível. | P0 |
| RF-02 | Importar CSV e XLSX no layout definido na seção 5; recusar arquivo estruturalmente incompatível sem gravar fatos de jornada. | P0 |
| RF-03 | Validar cada linha, registrar rejeições com código e número da linha e persistir somente fatos válidos. | P0 |
| RF-04 | Detectar replays de arquivos, duplicatas de registros e conflitos de conteúdo conforme RN-04 a RN-06. | P0 |
| RF-05 | Disponibilizar histórico de importações e conciliação de linhas aceitas, duplicadas e rejeitadas. | P0 |
| RF-06 | Consultar via SQL jornada prevista, trabalhada, ausências, horas extras, absenteísmo e colaboradores com registros por filial e período. | P0 |
| RF-07 | Exibir os indicadores, gráficos e cobertura dos registros no dashboard com filtros de período e filial. | P0 |
| RF-08 | Exportar XLSX com resumo, registros filtrados e, mediante seleção de uma importação, seu relatório de qualidade. | P0 |

### 3.2 Requisitos não funcionais

| ID | Critério verificável |
|---|---|
| RNF-01 — Reprodutibilidade | Instalação em ambiente Python limpo, seed e execução documentadas; sem credenciais ou rede após instalação das dependências. |
| RNF-02 — Integridade | Restrições e transações SQLite preservam INV-01 a INV-06; integração testada com banco real. |
| RNF-03 — Segurança e privacidade | Apenas fixtures sintéticas no repositório; SQL parametrizado; nenhum arquivo recebido é executado; banco e uploads locais ignorados pelo Git. |
| RNF-04 — Capacidade | Demonstrar importação de 10.000 linhas sintéticas em uma execução local, com contagens corretas e sem erro de recursos. Medir tempo total e ambiente; não impor SLO de latência antes de medir baseline. |
| RNF-05 — Usabilidade | Fluxo importação → resumo → filtros → exportação acessível pela interface; erros claros e estados vazios tratados; rótulos textuais sem depender apenas de cor. |
| RNF-06 — Recuperação | Falha de gravação reverte fatos e histórico daquela transação; repetir a operação após resolver a falha não duplica registros. |
| RNF-07 — Manutenibilidade | Regras de negócio isoladas da interface, SQL analítico identificável, comandos de verificação documentados, testes determinísticos em banco temporário. |

As metas de capacidade e a escolha de um operador local são propostas de escopo, não requisitos de uma empresa real.

## 4. Domínio, regras de negócio e invariantes

### 4.1 Linguagem do domínio

- **Filial:** unidade fictícia identificada por código estável.
- **Colaborador:** matrícula fictícia globalmente única, vinculada a uma filial fixa durante o período demonstrado.
- **Registro de jornada:** fato diário consolidado, não uma batida de ponto individual.
- **Importação:** processamento de um arquivo identificado pelo SHA-256 dos bytes originais.
- **Duplicata:** registro com mesma identidade e mesmos valores normalizados de um fato já aceito ou repetido no arquivo.
- **Conflito:** mesma identidade de registro, mas conteúdo normalizado divergente.
- **Rejeição:** linha inválida ou conflitante que não gera alteração no fato persistido.

### 4.2 Regras de negócio propostas (aprovação humana antes da implementação)

| ID | Regra |
|---|---|
| RN-01 | Cada fato pertence a um colaborador cadastrado e a uma data civil. A filial é obtida do cadastro sintético, que é fixo no MVP. Matrículas desconhecidas são rejeitadas. |
| RN-02 | O grão é um registro consolidado por matrícula e data; não há múltiplos turnos ou transferências de filial no modelo demonstrativo. |
| RN-03 | Horas são representadas em minutos inteiros não negativos. Para o cenário simplificado, `ausencia <= prevista`, `extra <= trabalhada` e `trabalhada = prevista - ausencia + extra`. Jornada prevista zero é permitida, inclusive com extra informado. Nenhuma inferência de falta ou hora extra a partir de batidas de ponto. |
| RN-04 | Repetição do mesmo arquivo por hash devolve o resultado original, sem criar novo lote ou novos fatos. Arquivo diferente com fatos idênticos gera novo lote, mas não novos fatos para as duplicatas. |
| RN-05 | Fato já existente e idêntico: duplicata, sem atualização. Fato já existente e divergente: rejeição `CONFLICT_EXISTING`. Nunca sobrescrever silenciosamente. Correções de fatos e estornos estão fora do MVP. |
| RN-06 | Para uma chave ainda inexistente, se houver conteúdos válidos divergentes no mesmo arquivo, rejeitar todas as linhas válidas dessa chave (`CONFLICT_IN_FILE`). Se todos os conteúdos válidos forem idênticos, aceitar a primeira linha e marcar as demais como duplicatas. Linhas inválidas são rejeitadas antes da comparação. Se já houver fato no banco, comparar cada linha válida com o fato persistido (RN-05). |
| RN-07 | Erros de estrutura rejeitam o arquivo inteiro. Erros de linha permitem importação parcial; fatos aceitos, resultados por linha e resumo são gravados em uma única transação. Falha técnica implica rollback integral daquela importação. |
| RN-08 | Indicadores consideram apenas fatos persistidos e os filtros selecionados; dados ausentes não equivalem a zero de absenteísmo. Indicadores com denominador zero são exibidos como N/D. |
| RN-09 | Os dados são exclusivamente sintéticos. Não importar informações reais de ponto, CPF, salário, afastamento médico ou outras informações pessoais. |

RN-03 é uma convenção de dados consolidados para o exercício, não interpretação legal de horas extras ou absenteísmo. Não se presume que a CLAMED adote essa regra.

### 4.3 Indicadores e semântica SQL

| Indicador | Definição |
|---|---|
| Jornada prevista (h) | `SUM(scheduled_minutes) / 60.0` |
| Jornada trabalhada (h) | `SUM(worked_minutes) / 60.0` |
| Ausências (h) | `SUM(absence_minutes) / 60.0` |
| Horas extras (h) | `SUM(overtime_minutes) / 60.0` |
| Absenteísmo observado (%) | `100.0 * SUM(absence_minutes) / NULLIF(SUM(scheduled_minutes), 0)` |
| Colaboradores com registros | `COUNT(DISTINCT employee_id)` no recorte; não representa headcount nem colaboradores ativos. |
| Cobertura informativa | Quantidade de registros diários, colaboradores com registros e colaboradores cadastrados nas filiais filtradas; informar que não há calendário esperado de jornadas. |

A taxa consolidada usa a razão entre somas, nunca a média simples das taxas das filiais. Para períodos sem fatos, exibir estado vazio e N/D para taxas; não interpretar ausência de dados como ausência de problemas. Arredondar apenas na apresentação (2 casas para horas e percentuais). Filtros de data são inclusivos, em datas civis ISO, sem conversão de fuso horário. Uma série mensal agrega por ano/mês da data do fato; não preencher meses sem dados com taxas zero.

### 4.4 Invariantes e proteção

| ID | Propriedade | Controle estrutural / aplicação | Evidência exigida |
|---|---|---|---|
| INV-01 | Um único fato por colaborador e data | `UNIQUE(employee_id, work_date)` | Inserção duplicada rejeitada no SQLite real. |
| INV-02 | Fatos referenciam cadastro existente | FK `NOT NULL`, `PRAGMA foreign_keys=ON` em toda conexão | Inserção órfã falha. |
| INV-03 | Valores de jornada respeitam RN-03 | Validador Python, `INTEGER` com verificação de tipo e `CHECK` no SQL | Entradas negativas, fracionárias ou inconsistentes falham. |
| INV-04 | Replay não altera fatos; conflito não sobrescreve | `UNIQUE(file_hash)`, chave do fato e transação; sem `INSERT OR REPLACE` | Replay binário, arquivo renomeado, replay lógico e conteúdo divergente. |
| INV-05 | Lote concluído possui fatos e resultados conciliados | Transação única, resultado por linha com chave única, resumo derivado dos resultados | Falha injetada causa rollback; `total = aceitas + duplicadas + rejeitadas`; aceitas correspondem a fatos novos. |
| INV-06 | Dashboard e exportação calculam os mesmos indicadores | Funções SQL compartilhadas e filtros normalizados; consultas em snapshot de leitura quando múltiplas | Fixture de referência e comparação dashboard/exportação. |

Regras escritas em Markdown são soft rules. Constraints e transações efetivamente executadas são controles estruturais; testes e CI verificam a proteção dentro de seu escopo, não garantem correção universal.

## 5. Contrato de entrada e saída

### 5.1 Layout v1

CSV UTF-8 (BOM permitido), delimitador vírgula, ou XLSX sem macros, com uma aba chamada `attendance`. Cabeçalhos obrigatórios, sem colunas extras ou repetidas; a ordem pode variar. Uma linha corresponde a um fato diário. Cabeçalho na linha 1; linha de dados a partir da 2. Linhas totalmente vazias são ignoradas, mantendo a numeração original para diagnóstico.

```csv
employee_code,work_date,scheduled_minutes,worked_minutes,absence_minutes,overtime_minutes
E001,2026-11-03,480,510,0,30
E002,2026-11-03,480,420,60,0
E003,2026-11-03,480,480,0,0
```

- `employee_code`: string não vazia, código existente no seed (preservar zeros à esquerda; XLSX deve usar texto).
- `work_date`: CSV `YYYY-MM-DD`; XLSX texto ISO ou célula de data sem componente de hora. Validar data de calendário real. Não interpretar formatos ambíguos.
- Campos de minutos: inteiros de 0 a 1.440, sem preenchimento automático de vazios; rejeitar booleanos, fórmulas, frações, valores infinitos ou não numéricos. XLSX pode representar inteiro como número exato ou texto decimal inteiro. Validar RN-03.
- Limites propostos de entrada local: 10 MiB por arquivo e 10.000 linhas não vazias. Verificar limite também durante leitura; XLSX somente com dados sintéticos confiáveis, sem avaliar fórmulas nem seguir links externos. Arquivo corrompido, formato incorreto ou acima do limite: erro estrutural.
- Arquivo com cabeçalho válido e zero registros: rejeitar com `EMPTY_FILE`. Nunca gerar importação de sucesso vazia.

A fixture de referência inclui pelo menos duas filiais e três colaboradores fictícios. Não cadastrar pessoas automaticamente durante a importação.

### 5.2 Resultado

O importador devolve identificação do lote, status, total de linhas, aceitas, duplicadas, rejeitadas e indicação de replay. Histórico de lotes concluídos inclui status `COMPLETED` ou `COMPLETED_WITH_REJECTIONS`; mesmo um arquivo estruturalmente válido com todas as linhas rejeitadas gera lote auditável. Erros estruturais ou técnicos não geram lote concluído e são retornados na interface e registrados em log de aplicação sem payload bruto.

Códigos mínimos de diagnóstico: `INVALID_FILE`, `INVALID_HEADER`, `EMPTY_FILE`, `LIMIT_EXCEEDED`, `MISSING_FIELD`, `INVALID_DATE`, `INVALID_MINUTES`, `UNKNOWN_EMPLOYEE`, `INCONSISTENT_ATTENDANCE`, `DUPLICATE`, `CONFLICT_EXISTING`, `CONFLICT_IN_FILE`, `DATABASE_ERROR`.

Cada linha processada tem um único resultado final (`ACCEPTED`, `DUPLICATE`, `REJECTED`), com um motivo principal estável e detalhes seguros quando úteis. A ordem de validação deve ser determinística. O relatório de qualidade não precisa armazenar a linha bruta para cumprir o objetivo do MVP.

## 6. Casos de uso críticos

### UC-01 — Importar jornada (RF-01 a RF-05)

- Ator: analista local; pré-condição: banco inicializado, arquivo sintético no layout v1.
- Fluxo: selecionar arquivo → validar estrutura → identificar replay → normalizar/validar linhas → classificar duplicatas/conflitos → gravar fatos e resultados atomicamente → apresentar resumo e detalhes.
- Alternativas: arquivo incompatível gera erro sem fatos; linhas inválidas são registradas; replay mostra lote anterior; falha SQLite provoca rollback e erro recuperável.
- Pós-condição: cada linha elegível tem resultado final e todos os totais conciliam, ou nenhum efeito parcial permanece em caso de falha técnica.

### UC-02 — Consultar indicadores (RF-06 e RF-07)

- Ator: analista/gestor fictício; pré-condição: banco inicializado.
- Fluxo: escolher data inicial/final e filial ou todas → validar filtros → executar consultas SQL → exibir KPIs, comparativo por filial, série mensal e cobertura.
- Alternativas: datas invertidas retornam erro; recorte sem dados mostra estado vazio; taxa com jornada prevista zero mostra N/D.
- Pós-condição: leitura sem mutação de fatos e resultados coerentes com as regras da seção 4.

### UC-03 — Exportar relatório (RF-08)

- Ator: analista; pré-condição: filtros válidos.
- Fluxo: selecionar exportação → consultar a mesma fonte de indicadores → gerar workbook XLSX com resumo e registros filtrados; opcionalmente incluir aba de qualidade do lote selecionado, claramente identificada e independente dos filtros de jornada.
- Alternativas: sem fatos, exportar cabeçalhos e resumo com N/D; falha de geração informa erro sem alterar banco.
- Pós-condição: arquivo reaberto por leitor XLSX contém os valores esperados; não contém fórmulas introduzidas por entradas textuais.

## 7. Design técnico

### 7.1 Arquitetura

Aplicação Python local, modular por responsabilidade, com SQLite embutido. Sem servidor de API separado: Streamlit chama funções Python diretamente. Pandas para leitura/manipulação tabular, OpenPyXL para XLSX e `sqlite3` da biblioteca padrão para persistência explícita. Consultas analíticas em SQL, sem substituir SQL por agregações exclusivamente em Pandas.

```mermaid
flowchart LR
    A[CSV / XLSX sintético] --> B[Streamlit]
    B --> C[Importador e validação]
    C --> D[(SQLite)]
    B --> E[Analytics SQL]
    E --> D
    E --> B
    B --> F[Exportador XLSX]
    F --> E
```

| Escolha | Justificativa / trade-off |
|---|---|
| Python 3.12 (proposto) | Base única para desenvolvimento e CI, compatível com objetivo didático. Validar instalação na fundação. |
| SQLite + `sqlite3` | Sem infraestrutura externa, SQL visível e transações; execução local de um operador. PostgreSQL apenas se houver necessidade concreta de acesso concorrente ou servidor. |
| Pandas + OpenPyXL | Adequados para arquivos tabulares e Excel; validação explícita impede coerções silenciosas de matrícula e valores. |
| Streamlit | Dashboard em Python com pouco código; sem frontend separado. |
| Pytest + Ruff + GitHub Actions | Testes, lint e verificação automatizada reproduzível. Não introduzir mypy obrigatório ou ORM sem necessidade demonstrada. |

Fronteiras: interface → funções de importação/analytics/exportação; estas usam `database` para conexões. Validadores não dependem da interface nem escrevem no banco. Exportador usa resultados de analytics. Não criar interfaces abstratas, repositories genéricos ou injeção de dependência complexa.

### 7.2 Modelo relacional

```mermaid
erDiagram
    BRANCHES ||--o{ EMPLOYEES : possui
    EMPLOYEES ||--o{ ATTENDANCE : registra
    IMPORT_LOGS ||--o{ ATTENDANCE : origina
    IMPORT_LOGS ||--o{ IMPORT_RESULTS : classifica
```

| Tabela | Colunas essenciais e restrições |
|---|---|
| `branches` | `id` PK, `code` UNIQUE NOT NULL, `name` NOT NULL. |
| `employees` | `id` PK, `employee_code` UNIQUE NOT NULL, `branch_id` FK NOT NULL. Sem nomes pessoais, CPF ou dados sensíveis. |
| `attendance` | `id` PK, `employee_id` FK NOT NULL, `work_date` TEXT NOT NULL, quatro colunas de minutos INTEGER NOT NULL com CHECK de tipo/faixa/relação (RN-03), `import_id` FK NOT NULL, UNIQUE(employee_id, work_date). |
| `import_logs` | `id` PK, `file_hash` UNIQUE NOT NULL, `filename` NOT NULL (nome base sanitizado), `imported_at` UTC ISO NOT NULL, `status` CHECK NOT NULL. Contagens derivadas de `import_results`. |
| `import_results` | `import_id` FK, `row_number` INTEGER, `outcome` CHECK, `reason_code` quando aplicável, `employee_code` e `work_date` normalizados quando válidos (opcionais), `attendance_id` FK opcional, PK(import_id, row_number). `attendance_id` obrigatório para ACCEPTED/DUPLICATE e nulo para REJECTED. |

O quinto objeto (`import_results`) permite rastrear cada linha e evita depender de contadores manuais inconsistentes. Para cada ACCEPTED, verificar vínculo ao fato recém-criado do mesmo lote; para DUPLICATE, vínculo ao fato correspondente (pode ser de outro lote). Essa propriedade cruzada é imposta no caminho de importação e verificada em integração, sem triggers adicionais no MVP.

- Inicializar schema versionado (`sql/schema.sql`, versão 1). Alterações futuras exigem migração explícita ou reset documentado de dados sintéticos, nunca reset silencioso.
- Habilitar FK por conexão, usar parâmetros SQL, transação `BEGIN IMMEDIATE` na classificação dependente do banco e persistência, com rollback em exceção. Validar/parsing do arquivo antes da transação de escrita. Rechecar hash dentro da transação.
- SQLite serializa as escritas; MVP não oferece execução multiusuário. Tratar lock como erro recuperável, sem loops de retry ilimitados.
- Índices iniciais: os de PK/UNIQUE; considerar índice de `work_date` ou `employees.branch_id` somente se EXPLAIN QUERY PLAN e medições justificarem. Não otimizar antecipadamente.
- Datas de jornada em ISO civil; timestamps de importação UTC. Cadastro de filial fixo: mudança de lotação ou histórico exige redesign de atribuição temporal.
- Dados sintéticos descartáveis; recuperar o ambiente recriando banco e reimportando fixtures. Não excluir automaticamente um banco existente. Nenhum backup de produção prometido.

### 7.3 Segurança, confiabilidade e operação

| Risco | Controle proporcional |
|---|---|
| SQL injection | Queries parametrizadas; seleção de filtros por valores, não interpolação de SQL. |
| Conteúdo de arquivo não confiável | Validar tipo/layout/limites, rejeitar fórmulas e macros, não executar conteúdo, não usar nome do arquivo como caminho. Interface local apenas. |
| Vazamento de dados | Fixtures sintéticas; `.gitignore` para DB, uploads, exports, logs e `.env`; não publicar dados reais, não enviar dados a LLMs. |
| Injeção em planilha de saída | Exportar campos textuais explicitamente como texto; não permitir fórmulas oriundas de entradas; teste de reabertura XLSX. |
| Falha parcial ou corrupção lógica | Constraints, transação, rollback, testes de integração; não usar `INSERT OR IGNORE` indiscriminadamente para esconder erros. |
| Dependência vulnerável | Dependências fixadas, execução local, revisão básica de dependências antes de publicar; não prometer segurança absoluta. |

Observabilidade: logging padrão Python com identificação de lote quando disponível, evento, status, duração e contagens. Sem dados brutos ou stack traces na interface. Erros técnicos devem ser distinguíveis de rejeições de negócio. Não introduzir stack de observabilidade dedicada.

## 8. Fundação de engenharia e estrutura mínima

Estrutura-alvo, não arquivos já implementados. `docs/PRODUCT.md` e `docs/DESIGN.md` são consolidados neste documento para evitar duplicação, conforme §8 do playbook.

```text
peopleops/
├── README.md
├── AGENTS.md
├── docs/
│   ├── PEOPLEOPS_SCOPE.md          # este documento: fonte de verdade
│   └── ENGINEERING_PLAYBOOK.md     # referência de processo fornecida
├── app.py                         # interface Streamlit
├── src/
│   ├── __init__.py
│   ├── database.py                # conexão, schema e seed
│   ├── importer.py                # fluxo de importação
│   ├── validators.py              # normalização e regras
│   ├── analytics.py               # leitura e indicadores SQL
│   └── exporter.py                # geração XLSX
├── sql/
│   ├── schema.sql
│   └── metrics.sql                # ou arquivos por consulta, se clareza exigir
├── data/                          # apenas fixtures sintéticas versionadas
├── tests/
├── .github/workflows/ci.yml
├── requirements.txt               # dependências fixadas na fundação
├── pyproject.toml                  # configuração Ruff/Pytest, se necessária
└── .gitignore
```

Comandos-alvo (a validar na TASK-01; não foram executados nesta etapa):

```bash
python -m venv .venv
# Ativar o ambiente conforme o SO (documentar Linux/WSL e Windows no README)
python -m pip install -r requirements.txt
python -m streamlit run app.py
python -m pytest -q
python -m ruff check .
```

O primeiro comando de execução da aplicação deve inicializar de forma idempotente o banco local e seed, ou o README deve documentar explicitamente um comando de inicialização real. Testes usam arquivo SQLite temporário por execução e nunca o banco da demonstração. `AGENTS.md` curto deve apontar para este documento e para o playbook §§1–5, 6.4, 8 e 11; registrar somente comandos efetivamente validados, limites e passos de verificação. Não copiar o manual integral para o contexto operacional.

CI executará instalação limpa, lint e testes em Python 3.12. Configurar proteção de branch exigindo checks se disponível; caso não seja possível, registrar limitação e fazer integração manual com evidência. CI sem proteção não constitui hard rule de merge. Não criar orquestrador, Evals ou Skills especializadas nesta fase. A verificação cabe no README/AGENTS.md até haver necessidade de separação.

## 9. Roadmap por fatias verticais

Cada tarefa entrega comportamento observável, com código, testes e evidência no mesmo incremento. Detalhar somente a fatia que será iniciada. Todas são L1 enquanto respeitarem as restrições da seção 1.2; mudanças nas regras de jornada, no schema ou nos gates precisam de revisão específica do impacto.

### TASK-01 — Primeira fatia vertical: importar e consultar um CSV

- Dependências: aprovação das decisões D-01 a D-04 (seção 12).
- Objetivo: iniciar o ambiente e importar uma fixture mínima com duas linhas válidas, persistir e consultar um indicador por filial via interface Streamlit.
- Escopo: ambiente, dependências, schema/seed, interface mínima, CSV, validações básicas e constraints, persistência transacional, resultado visível e primeira consulta SQL. Não implementar XLSX, dashboard completo ou exportação nesta tarefa.
- Preservar INV-01, INV-02 e INV-03. Até TASK-02, uma importação que contenha linha inválida ou duplicata será recusada integralmente, sem efeitos; indicar explicitamente essa limitação temporária na interface e README. Nunca aceitar duplicatas ou sobrescrever fatos mesmo na primeira fatia.

| Aceite | Verificação |
|---|---|
| AC-01.1 | Instalação em ambiente limpo e execução pelos comandos documentados; CI passa. |
| AC-01.2 | Importar fixture com E001 em filial A (480 previstos, 510 trabalhados, 0 ausência, 30 extra) e E002 em filial B (480 previstos, 420 trabalhados, 60 ausência, 0 extra). SQLite contém dois fatos, dashboard mínimo mostra 0,5 h extra e taxa de 6,25% no total, 0% em A e 12,5% em B. |
| AC-01.3 | Em banco novo, tentativa de importar linha inválida, matrícula desconhecida ou duplicata no arquivo rejeita o lote temporariamente; nenhuma gravação parcial. |
| AC-01.4 | Inserção direta de fato órfão, negativo ou com chave duplicada falha sob as constraints; teste de integração com SQLite real. |
| AC-01.5 | Repetir a importação não cria novos fatos; a política final de replay com devolução do resultado original entra na TASK-02. |

Verificação: `python -m pytest -q`, `python -m ruff check .`, smoke manual pelo Streamlit e consulta ao banco. Registrar versão do Python e commit. A fatia somente será concluída quando for executável e verificável, não pela existência dos módulos.

### TASK-02 — Importação confiável e histórico

- Dependência: TASK-01. Requisitos RF-02 a RF-05; INV-01 a INV-05.
- Objetivo: concluir a semântica de importação parcial, replay e conflitos; apresentar histórico e detalhes por linha.
- Escopo: hash, classificação determinística, tabela de resultados, transação única, mensagens de erro e importação XLSX com as mesmas regras do CSV.
- Aceite: AC-02.1 — fixture mista abaixo produz contagens esperadas; AC-02.2 — mesmo arquivo e arquivo renomeado devolvem o lote original; AC-02.3 — arquivo diferente com dados idênticos não duplica fatos; AC-02.4 — conflitos intra-arquivo e contra banco não sobrescrevem dados; AC-02.5 — falha injetada entre gravações reverte fatos e histórico; AC-02.6 — CSV e XLSX equivalentes geram fatos equivalentes em bancos novos, rejeitando estrutura inválida e fórmulas.
- Verificação: testes unitários de validação e integração com SQLite real; smoke de importação XLSX e consulta ao histórico. Não prosseguir com analytics completo se os totais não conciliarem.

### TASK-03 — Indicadores SQL e dashboard

- Dependência: TASK-02. Requisitos RF-06 e RF-07; INV-06.
- Objetivo: disponibilizar indicadores e filtros de período/filial, com gráfico de horas extras por filial, série mensal de absenteísmo e cobertura informativa.
- Aceite: AC-03.1 — totais exatos da fixture; AC-03.2 — filtros inclusivos e independentes; AC-03.3 — taxa consolidada ponderada correta, incluindo filiais com jornadas de tamanhos diferentes; AC-03.4 — denominador zero/recorte vazio não gera taxa falsa; AC-03.5 — série mensal mantém lacunas sem dados; AC-03.6 — interface apresenta KPIs e estados de erro/vazio sem modificar fatos.
- Verificação: consultas SQL contra fixtures conhecidas, testes de filtros e cálculos e smoke visual com dados sintéticos. Não usar médias de percentuais por filial.

### TASK-04 — Exportação e release de portfólio

- Dependência: TASK-03. Requisitos RF-08, RNF-01 a RNF-07; INV-06.
- Objetivo: exportar relatório e tornar a jornada reproduzível por um avaliador.
- Aceite: AC-04.1 — XLSX reaberto contém resumo e registros com mesmos filtros/totais da interface; AC-04.2 — relatório de qualidade opcional concilia lote selecionado; AC-04.3 — strings são exportadas sem fórmulas; AC-04.4 — execução de 10.000 linhas sintéticas registra ambiente, tempo e totais; AC-04.5 — instalação limpa, seed, smoke completo, lint e testes passam no commit de release; AC-04.6 — README explica o cenário, arquitetura, regras, limitações e execução, inclui imagem real da interface e dados sintéticos.
- Verificação: reabrir XLSX por OpenPyXL e comparar valores; teste de integração e smoke do fluxo completo; inspecionar arquivos versionados antes de publicar, removendo dados locais/segredos. Criar release/tag somente com aprovação do responsável.

Ordem: TASK-01 → TASK-02 → TASK-03 → TASK-04. Não é necessário paralelizar a implementação neste MVP. Documentação e criação de fixtures independentes podem evoluir junto das tarefas, desde que os contratos estejam definidos e sem alterações concorrentes de schema.

## 10. Estratégia de verificação e quality gates

### 10.1 Fixture de referência para importação mista (TASK-02)

Em banco recém-inicializado, E001/E002/E003 pertencem a filiais conhecidas; E999 não existe. Usar arquivo com cabeçalho da seção 5 e linhas:

```csv
employee_code,work_date,scheduled_minutes,worked_minutes,absence_minutes,overtime_minutes
E001,2026-11-03,480,510,0,30
E002,2026-11-03,480,420,60,0
E001,2026-11-03,480,510,0,30
E999,2026-11-03,480,480,0,0
E003,2026-11-03,480,-1,0,0
E003,2026-11-04,480,480,0,0
E003,2026-11-04,480,450,30,0
```

Resultado esperado: 7 linhas, 2 aceitas, 1 duplicada e 4 rejeitadas (matrícula desconhecida, minutos inválidos e dois conflitos). Dois fatos persistidos; 16 h previstas, 15,5 h trabalhadas, 1 h ausência, 0,5 h extra e absenteísmo de 6,25%. Reimportação binária devolve o mesmo lote; totais permanecem iguais. Estes são oráculos esperados, calculados por aritmética, não resultados de execução.

### 10.2 Cobertura por propriedade

| Propriedade | Teste / cenário mínimo |
|---|---|
| Contrato e validação | Unitário: cabeçalhos, códigos, datas impossíveis, valores vazios, negativos, fracionários, fórmulas, relações e limite de minutos. |
| Integridade relacional | Integração: PK/UNIQUE, FK efetivamente ativa, CHECK de tipo/faixa/relação, chave de resultado única. |
| Idempotência e conflitos | Integração: replay binário, arquivo renomeado, ordem de linhas diferente, duplicatas internas, conflitos internos e externos, nenhuma alteração dos fatos aceitos. |
| Atomicidade | Integração: exceção após primeira inserção e antes do commit; verificar ausência de efeitos parciais e retry seguro. |
| Indicadores | Integração: fixture mista, razão ponderada, datas de fronteira, zero denominador, filtros e meses sem dados. |
| Exportação | Integração: reabrir workbook e comparar valores e tipo de célula, inclusive texto com aparência de fórmula. |
| Segurança | Testes negativos de entrada, nomes de arquivo, strings usadas em SQL e XLSX; fixtures sem dados reais. |
| Jornada | Smoke manual real: importar → conferir resultado → filtrar → exportar; inspecionar banco e arquivo. |
| Capacidade | Rodar carga sintética de 10.000 linhas, documentar ambiente e duração; registrar baseline sem inventar SLO. |

Não exigir cobertura percentual arbitrária, suite de browser automation ou testes de concorrência extensos para uma interface local de um único operador. Acrescentar teste específico de disputa de escrita se o modo de operação mudar ou houver regressão relacionada.

### 10.3 Gates e evidências

**Definition of Ready:** objetivo e escopo limitados; decisões materiais aprovadas; dependências resolvidas; RF/RN/INV identificados; critérios e método de verificação definidos.

**Definition of Done:** critérios de aceite satisfeitos por execução real; lint/testes obrigatórios passam no commit candidato; revisão do diff e efeitos; documentação afetada atualizada; nenhum controle enfraquecido; limitações e cenários não executados informados. Se um cenário obrigatório falhar ou estiver bloqueado, não integrar até correção ou decisão explícita do responsável, conforme playbook.

**Procedimento de verificação mínimo (README/AGENTS):** identificar commit e ambiente → preparar banco temporário/fixtures → executar lint e testes → exercitar jornada relevante → inspecionar estado persistido e saída → comparar com critérios → registrar `PASS`, `FAIL`, `BLOCKED` ou `NOT_RUN`, comandos, exit codes e evidências. Não afirmar que um teste passou apenas porque o agente escreveu o teste. Nesta etapa todos os checks de implementação permanecem `NOT_RUN`.

**Política de autonomia:** o agente pode planejar, implementar e verificar uma tarefa aprovada. O responsável humano aprova mudanças de regras de negócio, ampliação do escopo, mudanças em constraints/gates e publicação. Não usar credenciais reais nem realizar ações externas automaticamente. Revisão de código separada da execução quando houver alteração relevante de integridade. Sem automerge autônomo por padrão. Em caso de falha relevante, reproduzir, corrigir e adicionar teste/constraint apropriado; Skills e Evals só diante de necessidade recorrente comprovada.

## 11. Entrega para GitHub e demonstração

O README será a entrada principal para recrutadores. Deve apresentar em linguagem objetiva:

1. Problema de negócio e resultado entregue, sem alegar uso por empresa real.
2. Screenshot da aplicação efetivamente executada, com dados sintéticos.
3. Instalação, inicialização e demonstração em poucos comandos reais.
4. Stack, diagrama enxuto e consultas SQL relevantes.
5. Exemplo de importação com erros e resultado esperado, incluindo replay.
6. Testes e CI, com referência à execução real; limitações e regras do exercício.

O autor deverá conseguir explicar: leitura CSV/XLSX, normalização de tipos em Python, `JOIN`, `GROUP BY`, `CASE` quando aplicável, `NULLIF`, diferença entre média simples e ponderada, PK/FK/UNIQUE/CHECK, transação e rollback, hash de arquivo versus chave lógica, e o motivo de não sobrescrever conflitos. Como prática, implementar ou modificar uma validação e uma consulta sem geração automática de código, rodando os testes para conferir.

Publicação de portfólio somente após a conclusão do MVP, revisão dos dados versionados e aprovação humana. Não há necessidade de deploy público; uma demonstração local com screenshot e README é suficiente para o objetivo inicial.

## 12. Decisões propostas e limites

As decisões abaixo foram formuladas para tornar o MVP verificável; não vieram do playbook nem de requisitos internos da CLAMED. O responsável deve aprová-las antes das tarefas afetadas. Alterações posteriores devem atualizar regras e testes associados, evitando duas fontes de verdade.

| ID | Decisão proposta | Impacto / gate |
|---|---|---|
| D-01 | Portfólio local, dados sintéticos, um operador e cadastro fixo, sem transferências ou desligamentos. | TASK-01; define risco e modelo de dados. |
| D-02 | Jornada diária consolidada em minutos, com ausência e hora extra fornecidas explicitamente e identidade aritmética da RN-03. | TASK-01; evita interpretações trabalhistas e cálculos implícitos. |
| D-03 | Identidade matrícula + data, dados imutáveis, duplicata idêntica ignorada, conflito rejeitado, replay por hash e importação parcial auditável. | TASK-01/02; define consistência e semântica de correção. |
| D-04 | Python 3.12 + SQLite + Pandas/OpenPyXL + Streamlit; capacidade proposta de 10.000 linhas e limite de 10 MiB. | TASK-01/02; confirmar viabilidade na fundação. |
| D-05 | Absenteísmo como razão de somas sobre dados observados, sem calendário esperado; contar colaboradores com registros, não headcount ativo. | TASK-03; impede interpretação incorreta de indicadores. |
| D-06 | Interface local e publicação somente de código e fixtures sintéticas; relatório com qualidade opcional por lote. | TASK-04; privacidade e consistência. |

### Evolução somente quando justificada

| Adiado | Gatilho para reconsiderar |
|---|---|
| Correções de jornada e transferências de filial | Necessidade real de histórico temporal, com política de revisão/estorno e rastreabilidade aprovada. |
| PostgreSQL, autenticação, permissões, backup | Uso multiusuário ou dados reais; reclassificar risco e modelar ameaças antes de iniciar. |
| API REST ou n8n | Existência de consumidor externo ou rotina de integração concreta. |
| Índices adicionais e otimizações | Baseline ou análise de consultas demonstra gargalo. |
| Feature Map separado, Verification Skill, Evals | Dificuldade recorrente de reproduzir jornadas ou necessidade demonstrada de medir agentes. |
| Deploy público | Benefício comprovado, controles de upload, privacidade e operação adequados; não é requisito de portfólio. |

## 13. Aplicação do Engineering Playbook

- §§1–2: valor antes de infraestrutura, controles proporcionais e classificação L1 condicionada ao uso sintético.
- §§3.1–3.4: produto, requisitos verificáveis, domínio, invariantes, contratos e design consolidados nas seções 1–7 deste escopo.
- §§3.5–3.8: fundação mínima, fatias verticais, gates e release nas seções 8–11.
- §§4–5: segurança, integridade, idempotência, performance e verificação nas seções 4–10.
- §§6–7: autonomia manual e progressiva, aprendizado por falhas; sem orquestrador ou Evals antecipados.
- §§8–12: documentação consolidada, IDs estáveis, rastreabilidade requisito → invariante → tarefa → teste e adoção apenas dos templates úteis.

Aprovação registrada no §12. O andamento e os gates das fatias ficam em TASK.md.
