# Gamma

Con forma $k>0$ y escala $\theta>0$, la densidad es $x^{k-1}e^{-x/\theta}/(\Gamma(k)\theta^k)$ para $x>0$. La media es $k\theta$ y la varianza $k\theta^2$. La forma entera recupera Erlang con tasa $1/\theta$. La forma unitaria recupera Exponencial.

- **Parametrización.** `scipy.stats.gamma(a=k, scale=theta)` y `Generator.gamma(k, theta)`.
- **Corrida académica.** $k=2.5,\ \theta=2$. La forma fraccionaria muestra un caso distinto de Erlang con media 5 y varianza 10.
- **Aceptación-rechazo.** La propuesta exponencial tiene media $k\theta$. Con $k>1$ el cociente alcanza su máximo en $x=k\theta$, con $M=k^k e^{1-k}/\Gamma(k)$. Para $k=1$, $M=1$. El modo directo está disponible también con $k<1$.
- **Aplicación.** Modelar duraciones de operaciones de almacenamiento cuando los tiempos son positivos y asimétricos.

[Gráfico de la corrida](../informe/evidencias/gamma.png)
