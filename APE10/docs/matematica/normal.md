# Normal

La densidad en $\mathbb R$ es $\phi((x-\mu)/\sigma)/\sigma$, con $\sigma>0$. Los momentos teóricos son $\mu$ y $\sigma^2$. SciPy usa `norm(loc=mu, scale=sigma)` y NumPy `Generator.normal(mu, sigma)`.

- **Corrida académica.** $\mu=50,\ \sigma=10$. Permite ilustrar variaciones aproximadamente simétricas de una latencia alrededor de 50 ms.
- **Aceptación-rechazo.** Se usa Laplace con ubicación $\mu$ y escala $\sigma$. Para $y=(x-\mu)/\sigma$ el cociente es $\sqrt{2/\pi}\exp(-y^2/2+|y|)$. Su máximo se alcanza en $|y|=1$, por lo que $M=\sqrt{2e/\pi}$.
- **Aplicación.** Aproximar pequeñas perturbaciones de rendimiento cuando los mecanismos de variación se agregan alrededor de un centro.

[Gráfico de la corrida](../informe/evidencias/normal.png) · [Convergencia de la media](../informe/evidencias/convergencia-normal.png)
