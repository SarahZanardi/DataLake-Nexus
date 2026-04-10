# DataLake Nexus

Projeto base para implantação de um **data lake simples, moderno e robusto**, estruturado em camadas **Raw → Bronze → Silver → Gold**.

## 🎯 Objetivo

O `DataLake Nexus` foi criado para servir como um ponto de partida confiável para:

- ingestão de dados brutos;
- padronização e validação de dados;
- geração de camadas analíticas;
- evolução futura para ambientes em nuvem.

## 🚀 Principais recursos

- arquitetura no padrão **Medallion**;
- pipeline local em `Python`;
- processamento com `Pandas` e `DuckDB`;
- estrutura compatível com `MinIO` e `PostgreSQL`;
- configuração simples por `.env` e `YAML`;
- geração de relatórios de qualidade.

## 🧱 Stack adotada

| Componente | Função |
|---|---|
| `Python` | ingestão e transformação |
| `Pandas` | manipulação de dados |
| `DuckDB` | agregação analítica, escrita Parquet e base analítica local |
| `Dash` | dashboard web para visualização dos indicadores |
| `MinIO` | armazenamento objeto compatível com S3 |
| `PostgreSQL` | base para metadados e governança futura |
| `Docker Compose` | execução local dos serviços |

## 📂 Estrutura do projeto

```text
projeto - data lake/
├── config/
│   └── pipeline.yaml
├── dashboard/
│   └── app.py
├── data/
│   ├── raw/
│   ├── bronze/
│   ├── silver/
│   ├── gold/
│   └── warehouse/
├── docs/
│   ├── arquitetura.md
│   └── roadmap.md
├── scripts/
│   ├── run_dashboard.ps1
│   └── run_pipeline.ps1
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── create_sample_data.py
│   └── pipeline.py
├── CHANGELOG.md
├── LICENSE
├── .env.example
├── .gitignore
├── docker-compose.yml
└── requirements.txt
```

## ▶️ Como executar

### 1. Preparar o ambiente

```powershell
cd "c:\Users\sarah.zanardi\Downloads\projeto - data lake"
Copy-Item .env.example .env
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Rodar o pipeline

```powershell
python -m src.pipeline
```

Ou, se preferir:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_pipeline.ps1
```

### 3. Abrir o dashboard

```powershell
python .\dashboard\app.py
```

Ou, se preferir:

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_dashboard.ps1
```

Acesse no navegador:

- `Dashboard`: `http://127.0.0.1:8050`

### 4. Subir a infraestrutura local com Docker

> Requer Docker instalado na máquina.

```powershell
docker compose up -d
```

Serviços disponíveis:

- `MinIO API`: `http://localhost:9000`
- `MinIO Console`: `http://localhost:9001`
- `PostgreSQL`: `localhost:5432`

## 📊 Saídas geradas

Após a execução, o projeto cria arquivos como:

- `data/raw/sales_raw.csv`
- `data/bronze/sales_bronze.parquet`
- `data/silver/sales_silver.parquet`
- `data/gold/sales_gold_summary.parquet`
- `data/gold/sales_gold_summary.csv`
- `data/gold/quality_report.json`
- `data/warehouse/datalake.duckdb`

## 🗺️ Documentação complementar

- arquitetura: [`docs/arquitetura.md`](docs/arquitetura.md)
- roadmap: [`docs/roadmap.md`](docs/roadmap.md)
- histórico de mudanças: [`CHANGELOG.md`](CHANGELOG.md)

## 🔭 Próximos passos

1. conectar uma fonte real de dados;
2. incluir orquestração do pipeline;
3. adicionar monitoramento e observabilidade;
4. evoluir para `AWS`, `Azure` ou `GCP`.

## 📄 Licença

Este projeto está distribuído sob a licença [`MIT`](LICENSE).
