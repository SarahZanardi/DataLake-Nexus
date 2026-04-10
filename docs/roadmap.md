# Roadmap do Projeto

## Visão

O objetivo do `DataLake-Nexus` é evoluir de um projeto local de demonstração para uma base robusta de ingestão, transformação e disponibilização analítica.

## Versão atual — `v0.1`

- arquitetura em camadas `Raw`, `Bronze`, `Silver` e `Gold`;
- pipeline local em `Python`;
- geração de saídas analíticas em `CSV` e `Parquet`;
- infraestrutura local com `Docker`, `MinIO` e `PostgreSQL`.

## Próxima versão — `v0.2`

### Prioridades

1. **Fonte real de dados**
   - conectar CSV externo, API ou banco relacional;
   - parametrizar múltiplas origens.

2. **Observabilidade**
   - logs estruturados;
   - alertas simples de falha;
   - histórico de execuções.

3. **Qualidade de dados**
   - regras adicionais de validação;
   - score de qualidade por carga;
   - auditoria de inconsistências.

## Evolução planejada — `v0.3`

- orquestração com `Prefect` ou `Airflow`;
- particionamento de dados por data/região;
- publicação para BI e dashboards;
- início de catálogo e governança.

## Meta futura — `v1.0`

- implantação em nuvem (`AWS`, `Azure` ou `GCP`);
- armazenamento em data lake corporativo;
- controle de acesso por perfil;
- monitoramento operacional e catálogo de dados.
