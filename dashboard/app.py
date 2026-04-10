from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
from dash import Dash, dash_table, dcc, html

ROOT_DIR = Path(__file__).resolve().parents[1]
DB_PATH = ROOT_DIR / "data" / "warehouse" / "datalake.duckdb"


def load_dashboard_data() -> tuple[dict[str, float], pd.DataFrame, pd.DataFrame]:
    if not DB_PATH.exists():
        raise FileNotFoundError(
            f"Banco analítico não encontrado em '{DB_PATH}'. Rode 'python -m src.pipeline' antes de abrir o dashboard."
        )

    with duckdb.connect(str(DB_PATH), read_only=True) as connection:
        kpi_row = connection.execute(
            """
            SELECT
                COUNT(DISTINCT order_id) AS total_orders,
                COUNT(DISTINCT customer) AS total_customers,
                ROUND(SUM(revenue), 2) AS total_revenue,
                ROUND(AVG(revenue), 2) AS avg_ticket
            FROM analytics.sales_silver
            """
        ).df().iloc[0]

        region_summary = connection.execute(
            """
            SELECT region, total_orders, total_items, total_revenue, avg_ticket
            FROM analytics.sales_gold_summary
            ORDER BY total_revenue DESC
            """
        ).df()

        daily_revenue = connection.execute(
            """
            SELECT
                order_date,
                ROUND(SUM(total_revenue), 2) AS total_revenue
            FROM analytics.vw_daily_revenue
            GROUP BY order_date
            ORDER BY order_date
            """
        ).df()

    daily_revenue["order_date"] = pd.to_datetime(daily_revenue["order_date"])

    kpis = {
        "Pedidos": int(kpi_row["total_orders"]),
        "Clientes": int(kpi_row["total_customers"]),
        "Receita Total": float(kpi_row["total_revenue"]),
        "Ticket Médio": float(kpi_row["avg_ticket"]),
    }
    return kpis, region_summary, daily_revenue


kpis, region_summary_df, daily_revenue_df = load_dashboard_data()

bar_chart = px.bar(
    region_summary_df,
    x="region",
    y="total_revenue",
    text="total_revenue",
    title="Receita por Região",
    color="region",
)
bar_chart.update_traces(textposition="outside")
bar_chart.update_layout(showlegend=False)

line_chart = px.line(
    daily_revenue_df,
    x="order_date",
    y="total_revenue",
    markers=True,
    title="Evolução diária da receita",
)

app = Dash(__name__)
app.title = "DataLake Nexus Dashboard"

metric_cards = html.Div(
    [
        html.Div(
            [html.H4(label), html.P(f"R$ {value:,.2f}" if "Receita" in label or "Ticket" in label else f"{value:,.0f}")],
            style={
                "flex": "1",
                "minWidth": "180px",
                "backgroundColor": "#f7f9fc",
                "padding": "16px",
                "borderRadius": "12px",
                "boxShadow": "0 1px 4px rgba(0,0,0,0.08)",
            },
        )
        for label, value in kpis.items()
    ],
    style={"display": "flex", "gap": "16px", "flexWrap": "wrap", "marginBottom": "24px"},
)

app.layout = html.Div(
    [
        html.H1("DataLake Nexus Dashboard"),
        html.P("Visão executiva dos dados processados na camada Gold do data lake."),
        metric_cards,
        html.Div(
            [
                dcc.Graph(figure=bar_chart, style={"flex": "1"}),
                dcc.Graph(figure=line_chart, style={"flex": "1"}),
            ],
            style={"display": "flex", "gap": "16px", "flexWrap": "wrap"},
        ),
        html.H2("Resumo analítico por região"),
        dash_table.DataTable(
            data=region_summary_df.to_dict("records"),
            columns=[{"name": col, "id": col} for col in region_summary_df.columns],
            style_table={"overflowX": "auto"},
            style_header={"backgroundColor": "#1f4e79", "color": "white", "fontWeight": "bold"},
            style_cell={"padding": "10px", "textAlign": "left"},
        ),
    ],
    style={"maxWidth": "1200px", "margin": "0 auto", "padding": "24px", "fontFamily": "Arial, sans-serif"},
)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8050, debug=False)
