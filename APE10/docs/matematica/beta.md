# Beta

Para $\alpha,\beta>0$, la densidad en $0<x<1$ es $x^{\alpha-1}(1-x)^{\beta-1}/B(\alpha,\beta)$. Sus momentos son

$$
\mu=\frac{\alpha}{\alpha+\beta},\qquad
\sigma^2=\frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}.
$$

- **Parametrización.** SciPy y NumPy reciben las formas $\alpha,\beta$ en `stats.beta` y `Generator.beta`.
- **Corrida académica.** $\alpha=2,\ \beta=5$. La densidad favorece proporciones bajas y tiene moda $0.2$.
- **Aceptación-rechazo.** La propuesta uniforme se habilita para $\alpha,\beta>1$. Si $a=\alpha-1,\ b=\beta-1$, se calcula la altura de la moda mediante $\log M=-a\log(1+b/a)-b\log(1+a/b)-\log B(\alpha,\beta)$. Esto evita redondear la moda a un extremo.
- **Aplicación.** Representar incertidumbre sobre la proporción de aciertos de una caché.

[Gráfico de la corrida](../informe/evidencias/beta.png)
