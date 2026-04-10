# Projeto Data Lake Simples e Robusto

Este projeto entrega uma base prática para implantação de um **data lake simples, mas robusto**, usando arquitetura em camadas **Raw → Bronze → Silver → Gold**.

## Objetivo

Criar uma estrutura inicial pronta para:
- receber dados brutos;
- padronizar e validar dados;
- gerar camadas analíticas;
- evoluir futuramente para AWS, Azure ou GCP.

## Stack proposta

- **Python** para ingestão e transformação
- **Pandas + DuckDB** para processamento local
- **MinIO** como armazenamento objeto compatível com S3
- **PostgreSQL** para metadados e futura governança
- **Docker Compose** para subir a infraestrutura local

## Estrutura do projeto

```text
projeto - data lake/
├── config/
│   └── pipeline.yaml
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   └── gold/
├── docs/
│   └── arquitetura.md
├── scripts/
│   └── run_pipeline.ps1
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── create_sample_data.py
│   └── pipeline.py
├── .env.example
├── .gitignore
├── docker-compose.yml
└── requirements.txt
```

## Como executar

### 1) Preparar ambiente

No PowerShell:

```powershell
cd "c:\Users\sarah.zanardi\Downloads\projeto - data lake"
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2) Subir infraestrutura local (opcional, mas recomendado)

```powershell
docker compose up -d
```

Serviços:
- **MinIO API:** `http://localhost:9000`
- **MinIO Console:** `http://localhost:9001`
- **PostgreSQL:** `localhost:5432`

### 3) Rodar pipeline

```powershell
python -m src.pipeline
```

Ou com o script:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

## Resultado esperado

Após a execução, serão gerados arquivos em:
- `data/raw/`
- `data/bronze/`
- `data/silver/`
- `data/gold/`

Especialmente:
- `sales_bronze.parquet`
- `sales_silver.parquet`
- `sales_gold_summary.parquet`
- `sales_gold_summary.csv`
- `quality_report.json`

## Próximos passos sugeridos

1. conectar uma fonte real (ERP, CSV, API, banco);
2. publicar a mesma arquitetura em nuvem;
3. adicionar orquestração com Airflow ou Prefect;
4. incluir monitoramento e catálogo de dados.
