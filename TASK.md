# PeopleOps — TASK.md

> Plano de execução do MVP · v0.1 · 15/12/2026
> D-01 a D-06 aprovadas. TASK-01 aceita pelo responsável. Resultados das fatias seguintes no §8.
> Objetivo: entregar um projeto de portfólio reproduzível em Python e SQL, não uma plataforma de RH de produção.

## 0. Instruções de execução

### Fontes de verdade

- `docs/PEOPLEOPS_SCOPE.md` — escopo v0.1, RF/RNF, regras RN, invariantes INV, contratos, decisões D e critérios AC.
- `docs/ENGINEERING_PLAYBOOK.md` — processo v1.0, especialmente §§1–5, 6.4, 8, 9.4 e 11.
- Este arquivo — ordem de execução e critérios operacionais das tarefas. Não substitui nem altera o escopo.

Os caminhos acima são os caminhos-alvo no repositório. Se os arquivos ainda estiverem fora dele, localize as versões fornecidas e organize-os na fundação; não invente seu conteúdo. Em caso de divergência material, pare a tarefa afetada e solicite decisão do responsável. Não trate a criação deste plano como aprovação das regras propostas.

### Política de execução

1. Inspecionar o repositório e as fontes de verdade; não pressupor que arquivos ou comandos já existam.
2. Confirmar aprovação das decisões relevantes. A primeira tarefa exige D-01 a D-04; a terceira, D-05; a quarta, D-06. Registrar aprovação explícita e eventuais alterações no escopo canônico.
3. Trabalhar em uma tarefa por vez, na ordem indicada. Antes de cada tarefa, detalhar apenas a fatia atual, inspecionando a implementação real.
4. Implementar a menor solução coerente, com código e testes no mesmo incremento. Preservar invariantes e contratos; não relaxar critérios para obter aprovação.
5. Executar checks e cenários obrigatórios, revisar o diff e registrar evidências reais. Não integrar enquanto houver falha obrigatória ou bloqueio sem resolução autorizada.
6. Ao terminar uma tarefa, apresentar evidências e limitações ao responsável. Avançar somente após aceite da fatia; não publicar nem criar release/tag sem autorização.
7. Não usar dados de RH reais, credenciais de produção, serviços pagos ou efeitos externos. Não introduzir APIs externas, ORM, Docker, microsserviços, abstrações genéricas, orquestração, Skills ou Evals sem necessidade aprovada.

### Risco e limites

L1 — execução local, um operador, dados sintéticos. Persistência exige constraints, transações e testes de integração reais. Uso de dados pessoais reais, upload público, múltiplos usuários ou adoção operacional bloqueiam a ampliação até reclassificação do risco. Mudanças nas regras de negócio, schema ou gates requerem revisão específica e aprovação humana.

## 1. Roadmap e estado

| ID | Entrega | Dependência | Status |
|---|---|---|---|
| TASK-01 | Primeira fatia CSV → SQLite → indicador Streamlit | D-01 a D-04 aprovadas | DONE |
| TASK-02 | Importação confiável, histórico e XLSX | TASK-01 aceita | VERIFYING |
| TASK-03 | Indicadores SQL e dashboard | TASK-02 aceita; D-05 aprovada | VERIFYING |
| TASK-04 | Exportação e release de portfólio | TASK-03 aceita; D-06 aprovada | VERIFYING |

Estados de tarefa: PENDING, BLOCKED, READY, IN_PROGRESS, VERIFYING, DONE. Resultados de verificação: PASS, FAIL, BLOCKED, NOT_RUN. Os resultados de implementação e verificação estão no §7. Não há necessidade de paralelizar as tarefas.

## 2. TASK-01 — Primeira fatia vertical: importar e consultar um CSV

- **Risco:** L1, com controles de integridade persistente.
- **Dependências:** aprovação explícita de D-01 a D-04 (escopo §12); Python 3.12 disponível ou viabilidade validada. Divergência de stack deve ser submetida ao responsável.
- **Requisitos:** RF-01, RF-02/03/04/06/07 parcialmente; RNF-01/02/03/06/07 na extensão aplicável.
- **Regras:** RN-01 a RN-03, RN-09 e política temporária de §9 TASK-01 do escopo.
- **Invariantes:** INV-01 a INV-03; impedir efeitos duplicados e gravações parciais desde a primeira fatia. Sem declarar RF-04/05 ou INV-04/05 integralmente concluídos antes da TASK-02.

### Objetivo

Um terceiro consegue instalar o projeto em ambiente limpo, abrir Streamlit, importar um CSV sintético mínimo e consultar os indicadores persistidos de jornada por filial. A demonstração deve atravessar a interface, a validação Python, o SQLite e a consulta SQL real.

### Escopo e sequência de implementação

#### 1. Fundação executável

- Inspecionar código existente; iniciar Git somente se necessário. Organizar fontes de verdade em `docs/` e manter este arquivo como plano operacional.
- Preparar ambiente Python 3.12, dependências fixadas compatíveis com a fatia, configuração mínima de Pytest/Ruff, `.gitignore` (ambientes virtuais, bancos, uploads, exports, logs, `.env` e caches locais).
- Criar README e AGENTS.md curtos, com comandos reais validados, limites, fontes de verdade e procedimento de verificação. Aplicar o playbook nas seções indicadas no escopo §8; não copiar o manual inteiro para AGENTS.md.
- Configurar CI GitHub Actions para instalação limpa, lint e testes em Python 3.12. Não alegar execução remota sem evidência; se não houver ambiente remoto disponível, registrar a limitação e manter o gate pendente.

#### 2. Persistência e seed

- Implementar `src/database.py` e `sql/schema.sql` conforme §7.2 do escopo, com versão de schema, inicialização e seed idempotentes. Usar as relações e colunas canônicas, incluindo suporte à origem do fato por lote; não inventar um modelo concorrente. Evoluir o resultado por linha na TASK-02, preservando fatos aceitos e vínculos.
- Seed com pelo menos duas filiais (A e B) e E001/E002/E003; E999 não cadastrado. E001 pertence a A e E002 a B. Apenas códigos sintéticos, sem nomes pessoais.
- Ativar `PRAGMA foreign_keys=ON` por conexão. Impor PK, FK, NOT NULL, UNIQUE de colaborador/data, CHECK de tipo inteiro, faixa de 0 a 1440 minutos e relações RN-03. Utilizar parâmetros SQL, transação `BEGIN IMMEDIATE` para classificação dependente do banco e escrita, rollback em falha.
- Não usar `INSERT OR REPLACE`, nem ignorar indiscriminadamente erros de integridade. Não apagar/resetar banco automaticamente. Testes usam banco temporário, não o banco da demo.

#### 3. CSV e validação

- Implementar o caminho CSV de `src/importer.py` e validações em `src/validators.py`, respeitando o contrato v1 do escopo §5: UTF-8/BOM, vírgula, cabeçalho exato em qualquer ordem, preservação de códigos, datas civis ISO válidas, minutos inteiros, RN-03 e limites de 10 MiB/10.000 linhas não vazias. Ignorar linhas totalmente vazias preservando sua numeração; rejeitar arquivo vazio/estrutura inválida.
- Separar parsing/validação anterior à transação das verificações que dependem do banco. Identificar arquivo por SHA-256 conforme modelo de importação. Validar matrícula existente; não cadastrar colaboradores a partir da planilha.
- **Limitação temporária explícita:** qualquer linha inválida ou duplicata no arquivo ou contra fato existente impede a importação inteira. Replay não cria novos fatos; devolver o lote original é funcionalidade da TASK-02. Não fazer importação parcial nem sobrescrita nesta etapa. Registrar a limitação na interface e README. Manter fatos, lote e registros já persistidos coerentes, sem efeitos parciais.
- Exibir mensagens compreensíveis, distinguindo entrada inválida de falha técnica; não expor payload bruto nem stack trace na interface.

#### 4. Primeira consulta e interface

- Implementar `src/analytics.py` e consulta SQL identificável em `sql/metrics.sql` (ou arquivo equivalente), com JOIN de cadastro e agregação de horas extras/absenteísmo total e por filial. Calcular taxa pela razão das somas, usar `NULLIF` para denominador zero e apresentar N/D quando indefinida.
- Implementar `app.py` mínimo em Streamlit: seleção/importação do CSV, resumo do resultado e indicador total/por filial. Estado inicial e ausência de dados tratados sem apresentar falsa taxa zero.
- Manter validadores independentes da interface, sem acesso direto ao banco; persistência e consultas usam o módulo database. Evitar camada abstrata de repositórios.

### Fixture mínima e oráculo independente

```csv
employee_code,work_date,scheduled_minutes,worked_minutes,absence_minutes,overtime_minutes
E001,2026-11-03,480,510,0,30
E002,2026-11-03,480,420,60,0
```

| Recorte | Fatos | Previstas (h) | Trabalhadas (h) | Ausências (h) | Extras (h) | Absenteísmo |
|---|---:|---:|---:|---:|---:|---:|
| Total | 2 | 16 | 15,5 | 1 | 0,5 | 6,25% |
| A | 1 | 8 | 8,5 | 0 | 0,5 | 0% |
| B | 1 | 8 | 7 | 1 | 0 | 12,5% |

Os valores são esperados, derivados da fixture; não resultados de teste executado.

### Critérios de aceite e verificação

| ID | Dado / quando / então | Evidência obrigatória |
|---|---|---|
| AC-01.1 | Ambiente limpo, ao instalar e iniciar pelos comandos documentados, a aplicação funciona e CI passa. | Instalação real, smoke, lint/testes e execução CI no commit candidato. |
| AC-01.2 | Banco novo, ao importar a fixture, persistem exatamente dois fatos e os indicadores correspondem ao oráculo acima. | Teste de integração com SQLite e smoke pela interface, comparando resultados. |
| AC-01.3 | Banco novo, ao importar arquivo contendo linha inválida, matrícula desconhecida ou duplicata, o lote inteiro é recusado. | Casos isolados incluindo linha válida seguida de inválida; inspeção de ausência de fatos e efeitos parciais. |
| AC-01.4 | Ao tentar inserir diretamente fato órfão, negativo ou chave duplicada, a constraint rejeita a escrita. | Testes SQLite real; incluir valores fracionários e relações RN-03 inconsistentes. |
| AC-01.5 | Ao repetir importação bem-sucedida, não são criados fatos adicionais. | Teste de integração e comparação de contagens e somas antes/depois. |

Testar ainda inicialização/seed repetidos, erros de contrato pertinentes ao CSV e rollback em falha técnica. A aprovação exige evidência do fluxo real, não apenas arquivos criados.

### Fora do escopo da tarefa

XLSX, importação parcial final, devolução do lote original em replay, histórico completo por linha, filtros/dashboard completo, exportação e publicação. Não antecipar infraestrutura de produção. Não substituir a política temporária por semântica não aprovada.

## 3. TASK-02 — Importação confiável e histórico

- **Risco:** L1, atenção especial à integridade e atomicidade.
- **Dependências:** TASK-01 aceita; decisões D-01 a D-04 aprovadas e contratos da fatia anterior verificados.
- **Requisitos:** RF-02 a RF-05; RNF-02/03/06/07; RN-01 a RN-07 e RN-09; INV-01 a INV-05.

### Objetivo e escopo

Completar a importação parcial auditável e equivalência CSV/XLSX, preservando fatos existentes. Implementar a semântica canônica de RN-04 a RN-07, substituindo explicitamente a limitação temporária da TASK-01. Completar `import_results`, histórico e detalhes de qualidade conforme §§5 e 7.2; derivar contagens dos resultados em vez de manter contadores inconsistentes. Não implementar dashboard completo ou exportação ainda.

Antes de implementar, inspecionar o schema e os dados da TASK-01 e planejar a evolução necessária, sem reset silencioso. Hash dos bytes é identidade do arquivo; matrícula + data é identidade do fato. Validar linhas antes de classificar conflitos e revalidar o hash dentro da transação de escrita. Para chaves novas com conteúdos válidos divergentes, rejeitar todos os válidos conflitantes; para chaves existentes, comparar cada válido com o fato persistido. Não sobrescrever. Persistir lote, fatos aceitos e resultados em transação única; falha técnica reverte tudo. Status, motivos, número de linha, vínculos e contagens seguem o contrato §5.2. Implementar XLSX com aba `attendance`, mesmos limites e sem fórmulas/macros/links externos executados. Aceitar apenas dados sintéticos confiáveis; formato incompatível não gera lote concluído.

### Oráculo da fixture mista (escopo §10.1)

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

Banco recém-inicializado: 7 linhas, 2 aceitas, 1 duplicada, 4 rejeitadas (matrícula desconhecida, minutos inválidos, dois conflitos internos), 2 fatos. Totais iguais à fixture mínima. Replay binário devolve o mesmo lote e mantém todos os totais.

### Critérios de aceite

| ID | Resultado esperado | Verificação |
|---|---|---|
| AC-02.1 | Fixture mista produz exatamente o oráculo; cada resultado tem vínculo e motivo coerentes. | Integração SQLite, inspeção de resultados e histórico na UI. |
| AC-02.2 | Reimportar os mesmos bytes, inclusive arquivo renomeado, devolve lote original sem novos fatos ou lote. | Testes de replay e estado persistido. |
| AC-02.3 | Arquivo diferente contendo fatos idênticos cria lote auditável, não duplica fatos. | Teste com bytes distintos e normalização equivalente. |
| AC-02.4 | Conflitos internos/externos respeitam RN-05/06, sem sobrescrita. | Testes com ordem de linhas alterada, inválidos antes de válidos e fato existente. |
| AC-02.5 | Falha injetada após escrita parcial reverte lote, fatos e resultados; retry seguro. | Integração SQLite real e comparação do estado antes/depois. |
| AC-02.6 | CSV e XLSX equivalentes geram fatos equivalentes em bancos novos; entradas estruturais inválidas e fórmulas rejeitadas conforme contrato. | Testes de parsing, integração e smoke XLSX. |

Verificar adicionalmente lote válido com todas as linhas rejeitadas, limites, resultado único por linha, motivos estáveis, vínculo obrigatório/nulo conforme outcome e ausência de lotes concluídos em erro estrutural/técnico. Executar regressão da TASK-01, atualizando exclusivamente expectativas temporárias substituídas pelo comportamento final explicitamente previsto no escopo. Não enfraquecer invariantes. Se contagens não conciliarem, não avançar.

## 4. TASK-03 — Indicadores SQL e dashboard

- **Risco:** L1; interpretação correta dos dados é essencial.
- **Dependências:** TASK-02 aceita e D-05 aprovada.
- **Requisitos:** RF-06/07; RNF-05/07; RN-08/09; INV-06 (base compartilhada para exportação posterior).

### Objetivo e escopo

Consultar fatos persistidos com filtros inclusivos de data civil e filial, sem mutação de dados. Entregar KPIs definidos no escopo §4.3, comparação de horas extras por filial, série mensal de absenteísmo e cobertura informativa. Usar SQL parametrizado, funções compartilháveis e snapshot de leitura quando múltiplas consultas precisarem refletir o mesmo estado. Não inferir headcount ativo, faltas não registradas, turnover ou metas de RH. Exibir meses sem dados como lacunas, taxa indefinida como N/D e aviso de que não existe calendário esperado. Arredondar somente na apresentação. Exportação fica para TASK-04.

### Critérios de aceite

| ID | Resultado esperado | Verificação |
|---|---|---|
| AC-03.1 | Totais e cobertura correspondem a fixtures conhecidas. | Consultas SQL com oráculos independentes. |
| AC-03.2 | Filtros de filial e datas inclusivas funcionam separadamente e combinados; datas invertidas rejeitadas. | Testes de fronteira e filtros. |
| AC-03.3 | Taxa global é razão das somas mesmo com jornadas previstas desiguais. | Fixture adicional calculada manualmente, que distingue média simples de razão ponderada. |
| AC-03.4 | Denominador zero e recorte vazio não produzem taxa falsa. | Testes SQL e smoke dos estados vazios/N/D. |
| AC-03.5 | Série mensal agrega por ano/mês e mantém lacunas sem observações. | Fixture temporal com mês intermediário ausente. |
| AC-03.6 | Interface apresenta indicadores, cobertura, filtros e erros sem mutação de fatos. | Smoke visual real; comparação do estado persistido antes/depois. |

Executar regressão das importações e verificar que a interface usa os mesmos cálculos SQL testados; não reimplementar fórmulas no frontend. Usar rótulos textuais, sem depender só de cor.

## 5. TASK-04 — Exportação e release de portfólio

- **Risco:** L1 enquanto local/sintético; publicação é ação externa sujeita a aprovação.
- **Dependências:** TASK-03 aceita e D-06 aprovada.
- **Requisitos:** RF-08, RNF-01 a RNF-07; RN-08/09; INV-06 e regressão dos demais invariantes.

### Objetivo e escopo

Gerar XLSX com resumo, registros filtrados e relatório de qualidade opcional de lote selecionado, reutilizando analytics e filtros do dashboard. Exportar campos textuais explicitamente como texto, inclusive strings que parecem fórmulas. Realizar demonstração de 10.000 linhas sintéticas, registrar ambiente, tempo e contagens sem inventar SLO. Finalizar README, fixtures, screenshot real e instruções de instalação/demo; verificar dependências e arquivos versionados. Preparar publicação, sem executar push público, tag ou release sem aprovação do responsável. Não implantar SaaS nem introduzir novas funcionalidades.

### Critérios de aceite

| ID | Resultado esperado | Verificação |
|---|---|---|
| AC-04.1 | XLSX reaberto contém resumo e registros equivalentes aos filtros/totais da interface. | Reabrir com OpenPyXL, comparar células e registros contra SQL. |
| AC-04.2 | Relatório opcional de qualidade concilia resultados do lote selecionado. | Comparar todas as contagens e linhas com histórico. |
| AC-04.3 | Texto de origem externa não vira fórmula na saída. | Reabrir workbook e verificar valores e tipos de célula. |
| AC-04.4 | Importação de 10.000 linhas sintéticas concluída com totais exatos e sem erro de recursos. | Registrar dataset, ambiente, duração, contagens; não declarar ganhos reais. |
| AC-04.5 | Instalação limpa, seed, smoke ponta a ponta, lint e testes passam no commit candidato ao release. | Logs reais, inspeção do banco e XLSX, CI; registrar limitações. |
| AC-04.6 | README explica problema, execução, arquitetura, regras e limitações; contém screenshot real e dados de exemplo sintéticos. | Revisão dos arquivos e reprodução por avaliador em ambiente limpo. |

Antes de publicar: verificar ausência de dados pessoais, bancos de execução, segredos e uploads privados no conteúdo versionado (incluindo histórico relevante); conferir licença e decisão de visibilidade com responsável, sem assumir autorização para divulgação. Release somente após aceite humano. O objetivo pedagógico do escopo §11 exige que o autor consiga explicar e modificar uma validação Python e consulta SQL sem geração automática, e verificar o resultado pelos testes.

## 6. Verificação comum a todas as tarefas

### Comandos-alvo (validar na fundação)

```bash
python -m venv .venv
# Ativar conforme o sistema operacional; documentar Linux/WSL e Windows.
python -m pip install -r requirements.txt
python -m pytest -q
python -m ruff check .
python -m streamlit run app.py
```

Estes são comandos planejados no escopo, não comandos já verificados. Adaptar somente se houver motivo concreto, validar o equivalente real e atualizar README/AGENTS.md. CI deve instalar e executar lint/testes em Python 3.12. Se proteção de branch não estiver disponível, documentar e integrar manualmente com evidência; não afirmar que existe hard gate protegido.

### Procedimento

- Identificar commit/diff, versão de Python, ambiente e fixtures.
- Rodar checks determinísticos e cenários associados aos AC da tarefa em banco temporário.
- Executar smoke pela interface onde exigido; inspecionar banco, logs e artefatos produzidos.
- Revisar o diff em busca de regressões, violações de invariantes e mudanças fora do escopo. Separar revisão da implementação quando houver alteração relevante de integridade.
- Corrigir defeitos e repetir checks afetados. Para erro recorrente, adicionar teste ou constraint proporcional. Escalar bloqueios, sem retries ilimitados ou redução de rigor.

### Definition of Ready

- [ ] Dependências concluídas e aceitas; decisões relevantes aprovadas.
- [ ] RF/RN/INV e contratos da tarefa lidos; dúvidas materiais resolvidas.
- [ ] Escopo limitado, estratégia de teste e evidências esperadas definidos.

### Definition of Done

- [ ] AC obrigatórios atendidos por execução real no commit candidato.
- [ ] Lint, testes e verificações exigidas passam; nenhuma proteção enfraquecida.
- [ ] Diff revisado, invariantes preservados, documentação afetada atualizada.
- [ ] Evidências e limitações registradas; cenários não executados não contam como PASS.
- [ ] Aceite do responsável obtido antes de avançar/integrar conforme política.

### Registro de entrega (preencher após cada tarefa)

```text
TASK-ID:
Status da tarefa:
Commit/diff e ambiente:
Decisões aprovadas:
Resumo das mudanças:
AC | PASS/FAIL/BLOCKED/NOT_RUN | evidência
Comandos executados e exit codes:
Smoke e inspeção do estado/artefatos:
Achados de revisão e correções:
Cenários não executados e motivo:
Riscos residuais e documentação afetada:
Aceite humano / próximo passo:
```

## 7. Registro de verificação da TASK-01

**Status: DONE.** O CI passou no commit `9d76d1e` e o responsável aceitou as evidências. [Execução do GitHub Actions](https://github.com/ViniciusDaCunha/PeopleOps/actions/runs/50146090412)

D-01 a D-06 aprovadas pelo responsável e registradas no escopo canônico. A política temporária da TASK-01 recusa integralmente entradas inválidas, duplicatas e conflitos. O lote persiste a origem dos fatos aceitos. O resultado por linha e a devolução do lote original entram na TASK-02. O parser da fatia usa a biblioteca padrão para preservar os textos do CSV e a numeração física.

Verificação local sobre o diff da TASK-01 em Ubuntu 24.04, Python 3.12.3, SQLite 3.45.1, Streamlit 1.52.2 e Chromium headless 153.0.8010.12.

| Critério | Resultado | Evidência |
|---|---|---|
| AC-01.1 | PASS | Instalação em venv limpo, execução local, lint e testes passaram. CI remoto passou no commit 9d76d1e. |
| AC-01.2 | PASS | Upload real da fixture no Chromium. SQLite confirmou dois fatos com minutos 480/510/0/30 e 480/420/60/0, ambos no lote 1. A interface exibiu 0,50 h extra e 6,25% no total, 0,00% em A e 12,50% em B. |
| AC-01.3 | PASS | Casos isolados de linha inválida depois de uma válida, matrícula desconhecida e duplicata. Cada caso verificou zero fatos e zero lotes. |
| AC-01.4 | PASS | SQLite rejeitou FK órfã, lote inexistente, valor negativo, fração, estouro de faixa, data impossível, relações inconsistentes e chave duplicada. |
| AC-01.5 | PASS | Replay no navegador e no teste de integração manteve dois fatos, um lote e os indicadores. |

- Ambiente limpo com `python3.12 -m venv --without-pip .venv`, instalação de pip com `python3.12 -m pip --python .venv install pip` e instalação dos requisitos com `.venv/bin/python -m pip install -r requirements.txt`. Exit code 0. O host não fornece ensurepip.
- `.venv/bin/python -m pytest -q` e `.venv/bin/python -m ruff check .`. Exit code 0, 33 testes passaram e o Ruff não reportou erros.
- `python -m streamlit run app.py --server.port=18501 --server.headless=true` em cópia temporária. Health HTTP 200, estado vazio com N/D, upload e replay pelo Chromium. O script de smoke saiu com código 0 após comparar a tabela e rodar `PRAGMA foreign_key_check` sem violações.
- A revisão da implementação conferiu o limite da transação, o tratamento de replay, os vínculos, a parametrização e a taxa SQL. Um trigger de teste provocou falha após o primeiro fato e verificou rollback de fatos e lote, seguido de retry seguro.

## 8. Verificação das TASK-02 a TASK-04

O responsável aceitou a TASK-01 e autorizou a execução em fila das três fatias com revisão consolidada ao final. A verificação abaixo foi executada com dados sintéticos e SQLite temporário.

| Critérios | Resultado | Evidência |
|---|---|---|
| AC-02.1–02.4 | PASS | A fixture mista produziu 7 linhas, 2 aceitas, 1 duplicada e 4 rejeitadas. O teste verificou os vínculos, motivos, ordem das linhas, replay binário renomeado e conflitos internos e externos. |
| AC-02.5–02.6 | PASS | Falha injetada após escrita reverteu lote, fatos e resultados. CSV e XLSX equivalentes produziram as mesmas métricas. O Chromium importou XLSX, abriu o histórico e confirmou replay com o mesmo lote. |
| AC-03.1–03.6 | PASS | SQLite verificou limites inclusivos, filtros combinados, razão ponderada de 10% com jornadas distintas, denominador zero e mês sem dados. O Chromium verificou estado vazio, cobertura e a taxa de 12,50% para B. Após o smoke ainda havia dois fatos, um lote e sete resultados. |
| AC-04.1–04.3 | PASS | O XLSX baixado no Chromium foi reaberto com OpenPyXL. A aba Registros tinha somente E002 em B, o resumo tinha 12,50% e a qualidade conciliava 7/2/1/4. O teste de integração verificou a célula de texto com aparência de fórmula. |
| AC-04.4 | PASS | CSV de 290.090 bytes, com E001 em 10.000 datas consecutivas desde 2000-01-01, 480 min previstos, 450 trabalhados e 30 de ausência por dia. Em 0,468 s, foram aceitas 10.000 linhas, sem duplicatas ou rejeições, com 80.000 h previstas, 75.000 trabalhadas, 5.000 de ausência e taxa de 6,25%. |
| AC-04.5 | VERIFYING | Instalação limpa, lint, testes e smoke locais verificados. CI da revisão candidata a confirmar. |
| AC-04.6 | PASS | README atualizado e screenshot real do dashboard incluído. A reprodução automatizada do roteiro usou ambiente isolado. |

Ambiente da carga e da verificação local: Ubuntu 24.04 x86_64, Intel Core i3-1005G1, Python 3.12.3, SQLite 3.45.1, Streamlit 1.52.2 e Chromium 153.0.8010.12. As 10.000 linhas foram geradas em memória e o tempo mediu apenas a importação, já com o schema e seed preparados.

Verificações locais: instalação em venv novo com `python3.12 -m venv --without-pip`, bootstrap de pip, `python -m pip install -r requirements.txt`, `python -m pip check`, `python -m pytest -q`, `python -m ruff check .` e `git diff --check`. O smoke iniciou o Streamlit, fez upload, selecionou B e o lote de qualidade, baixou o XLSX e inspecionou o banco com `PRAGMA foreign_key_check`.

A migração foi exercitada com o schema real do commit `9d76d1e`: preservou o fato 42, seu lote 9 e as FKs, e uma nova importação gerou resultados por linha. Os lotes legados aparecem sem a numeração original, que não foi capturada na primeira fatia. A revisão de exportação corrigiu a escrita de texto de diagnóstico inválido para XML, preservando o motivo de rejeição.

### Correções do review da candidata

As correções foram verificadas no diff local da branch `peopleops-mvp-candidate` sobre `9ff85ea`, comparado também com `main`. As regressões reproduziram os quatro achados antes da alteração. Os cinco casos focados passaram após a correção, assim como a suíte completa com 54 testes, Ruff e a checagem de espaços do Git.

No smoke com Chromium 153.0.8010.12 e SQLite temporário, o XLSX com formatação na coluna G e fórmula em minutos produziu duas linhas aceitas e uma rejeição `INVALID_MINUTES` na linha 5. Os campos de data permitiram recortes inclusivos em 2000-01-01 e 2070-01-01. O XLSX baixado para o primeiro recorte continha somente o fato da filial A, com 6,25% de absenteísmo, em concordância com o SQL. Um XLSX com membro comprimido danificado exibiu a mensagem de arquivo inválido e preservou o estado de um lote, dois fatos e três resultados, sem violações de chaves estrangeiras.

Comandos finais locais com exit code 0: `.venv/bin/python -m pytest -q`, `.venv/bin/python -m ruff check .`, `git diff --check` e `git diff main --check`. O CI remoto da candidata segue pendente.
