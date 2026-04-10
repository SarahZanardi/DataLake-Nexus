from __future__ import annotations

import random
from pathlib import Path

import pandas as pd


def create_sample_sales_csv(target_file: Path, rows: int = 120) -> Path:
    """Cria um CSV de exemplo para demonstrar o pipeline do data lake."""
    rng = random.Random(42)
    target_file.parent.mkdir(parents=True, exist_ok=True)

    customers = ["acme", "nova log", "via norte", "delta retail", "orbital"]
    products = ["notebook", "monitor", "teclado", "scanner", "impressora"]
    regions = ["sul", "sudeste", "nordeste", "centro-oeste"]

    records: list[dict[str, object]] = []
    base_date = pd.Timestamp.utcnow().normalize()

    for index in range(1, rows + 1):
        quantity = rng.randint(1, 10)
        unit_price = round(rng.uniform(80, 1500), 2)
        order_date = base_date - pd.to_timedelta(rng.randint(0, 45), unit="D")

        records.append(
            {
                "order_id": 1000 + index,
                "order_date": order_date.date().isoformat(),
                "customer": rng.choice(customers),
                "product": rng.choice(products),
                "quantity": quantity,
                "unit_price": unit_price,
                "region": rng.choice(regions),
            }
        )

    dataframe = pd.DataFrame(records)

    # Adiciona uma duplicidade proposital para demonstrar limpeza na camada silver.
    dataframe = pd.concat([dataframe, dataframe.iloc[[0]]], ignore_index=True)
    dataframe.to_csv(target_file, index=False)

    return target_file
