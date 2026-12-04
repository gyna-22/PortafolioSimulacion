"""Pruebas de round trip de las evidencias y preservación de la corrida."""

import json
from io import BytesIO

import pandas as pd
from matplotlib.image import imread

from simulador.core.registry import get
from simulador.plots.distribution_plot import plot_distribution
from simulador.services.export import figure_to_png_bytes, results_to_csv, save_all
from simulador.services.simulation import run_simulation


def test_csv_preserves_provenance_and_acceptance_counts():
    dist = get("poisson")
    result = run_simulation(dist, dist.defaults(), 100, 2**90, method="acceptance_rejection")
    data = results_to_csv([result])
    table = pd.read_csv(BytesIO(data), dtype={"Semilla": str})
    row = table.iloc[0]

    assert row["Distribución"] == "Poisson"
    assert row["Método"] == "Aceptación-rechazo"
    assert row["Semilla"] == str(2**90)
    assert json.loads(row["Parámetros"]) == result.params
    assert row["Propuestas"] == result.ar.n_proposed
    assert row["Aceptadas"] == row["Tamaño de muestra"] == 100


def test_save_all_creates_readable_png_and_csv(synthetic_result, tmp_path):
    output = tmp_path / "simulación"
    save_all([synthetic_result], output)

    figure = plot_distribution(synthetic_result, get("normal"))
    assert figure_to_png_bytes(figure).startswith(b"\x89PNG")
    saved = (output / "normal.png").read_bytes()
    assert imread(BytesIO(saved), format="png").shape[:2] == (720, 1200)
    assert (output / "resultados.csv").read_bytes() == results_to_csv([synthetic_result])
