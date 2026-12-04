# Erlang

Erlang es la suma de $k$ variables exponenciales independientes con la misma tasa $\lambda>0$ y $k$ entero positivo. Su densidad para $x>0$ es $\lambda^k x^{k-1}e^{-\lambda x}/(k-1)!$. El soporte es $[0,\infty)$, $\mu=k/\lambda$ y $\sigma^2=k/\lambda^2$.

- **Parametrización.** SciPy usa `erlang(a=k, scale=1/lam)` y NumPy muestrea con `Generator.gamma(shape=k, scale=1/lam)`.
- **Corrida académica.** $k=3,\ \lambda=0.5$. Interpreta el total como tres esperas medias de dos unidades.
- **Aceptación-rechazo.** La propuesta exponencial tiene media $k/\lambda$ y se aplica la misma cota que en Gamma con forma entera. Con $k=1$ coincide con Exponencial.
- **Aplicación.** Modelar el tiempo de una petición con varias etapas secuenciales independientes de igual tasa.

[Gráfico de la corrida](../informe/evidencias/erlang.png) · [Modelo Gamma](gamma.md)
