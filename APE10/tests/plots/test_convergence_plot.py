"""Pruebas de la referencia y de las ausencias en los ejes logarítmicos."""

import numpy as np
import pandas as pd

from simulador.plots.convergence_plot import plot_convergence


def test_convergence_plot_masks_zeros_and_keeps_the_original_table():
    frame = pd.DataFrame(
        {
            "Tamaño de muestra": [100, 200, 500],
            "Error absoluto de la media": [1, 0, 0.4],
            "Error relativo de la varianza": [0, np.nan, 0.1],
            "Referencia de la media": [0.8, 0.5, 0.3],
        }
    )
    original = frame.copy()
    mean_axis, variance_axis = plot_convergence(frame).axes

    assert all(a.get_xscale() == a.get_yscale() == "log" for a in (mean_axis, variance_axis))
    assert len(mean_axis.lines) == 2
    assert np.isnan(mean_axis.lines[0].get_ydata()[1])
    assert np.isnan(variance_axis.lines[0].get_ydata()[:2]).all()
    pd.testing.assert_frame_equal(frame, original)
