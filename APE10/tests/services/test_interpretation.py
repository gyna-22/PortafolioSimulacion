"""Comprueba que el texto de interpretación proceda de cada resultado."""

from dataclasses import replace

from simulador.services.interpretation import interpret


def test_identifies_the_distribution_and_a_close_observed_mean(synthetic_result, fake_distribution):
    markdown = interpret(synthetic_result, fake_distribution)

    assert "51" in markdown and "50" in markdown
    assert "cercana" in markdown and "Latencia" in markdown
    assert "tamaño de muestra" in markdown


def test_describes_a_large_deviation(synthetic_result, fake_distribution):
    result = replace(
        synthetic_result, experimental=replace(synthetic_result.experimental, mean=200)
    )
    assert "alejada" in interpret(result, fake_distribution)
