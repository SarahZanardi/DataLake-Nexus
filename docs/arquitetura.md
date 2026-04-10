# Arquitetura proposta

## Visão geral

Este projeto segue a abordagem **Medallion Architecture**:

1. **Raw**: recebe o dado original sem alteração.
2. **Bronze**: registra a ingestão com rastreabilidade.
3. **Silver**: limpa, padroniza e remove duplicidades.
4. **Gold**: entrega tabelas prontas para BI e indicadores.

## Componentes

| Componente | Papel |
|---|---|
| `MinIO` | armazenamento objeto compatível com S3 |
| `Python` | ingestão, validação e transformação |
| `DuckDB` | agregação analítica local |
| `PostgreSQL` | metadados, catálogo ou controle futuro |

## Fluxo recomendado

```text
Fonte CSV/API/Banco
   -> Raw
   -> Bronze
   -> Silver
   -> Gold
   -> Power BI / Dashboard / API
```

## Boas práticas incluídas

- separação por camadas;
- configuração por arquivo e variáveis de ambiente;
- validação mínima de qualidade;
- processamento idempotente;
- infraestrutura local com Docker.

## Evolução futura

- troca do MinIO por `AWS S3`, `Azure Data Lake` ou `Google Cloud Storage`;
- orquestração com `Airflow`, `Prefect` ou `Azure Data Factory`;
- monitoramento com `Prometheus` e `Grafana`;
- catálogo com `DataHub` ou `Microsoft Purview`.
