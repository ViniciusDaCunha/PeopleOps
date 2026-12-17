# Instruções do PeopleOps

- Produto, contratos e invariantes em `docs/PEOPLEOPS_SCOPE.md`. Sequência e critérios em `TASK.md`.
- Processo em `docs/ENGINEERING_PLAYBOOK.md`, §§1–5, 6.4, 8 e 11.
- Siga o README para preparar Python 3.12 e executar `python -m streamlit run app.py`.
- Rode `python -m ruff check .` e `python -m pytest -q` na revisão candidata.
- Use dados sintéticos e bancos temporários nos testes. Preserve constraints, transações e contratos.
- Faça o smoke da fatia atual, compare com seu oráculo, inspecione o SQLite e registre evidências e bloqueios em TASK.md.
