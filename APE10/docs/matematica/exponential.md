# Exponencial

La tasa $\lambda>0$ determina la densidad $\lambda e^{-\lambda x}$ para $x\ge0$, la media $1/\lambda$ y la varianza $1/\lambda^2$. La API de SciPy y el generador de NumPy reciben la escala $1/\lambda$.

- **Corrida académica.** $\lambda=0.5$, equivalente a dos unidades de espera media.
- **Aceptación-rechazo.** La propuesta didáctica usa tasa $\lambda/2$, o escala $2/\lambda$. El cociente $2e^{-\lambda x/2}$ tiene máximo 2 en $x=0$. La tasa teórica es 50 %.
- **Aplicación.** Modelar intervalos entre llegadas independientes a tasa constante a un servidor.

[Gráfico de la corrida](../informe/evidencias/exponential.png)
