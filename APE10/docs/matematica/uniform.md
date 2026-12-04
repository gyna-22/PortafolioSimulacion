# Uniforme

Con $a<b$, la densidad vale $1/(b-a)$ para $x\in[a,b]$ y cero fuera del intervalo. Su media es $(a+b)/2$ y su varianza es $(b-a)^2/12$.

- **Parametrización.** `scipy.stats.uniform(loc=a, scale=b-a)` para teoría y `Generator.uniform(a, b)` para muestreo.
- **Corrida académica.** $a=0,\ b=10$. El intervalo facilita comprobar $\mu=5$ y $\sigma^2=25/3$.
- **Aceptación-rechazo.** La propuesta coincide con el objetivo. $M=1$ y todas las propuestas se aceptan.
- **Aplicación.** Introducir un retardo aleatorio de reintento dentro de una ventana para reducir reconexiones simultáneas.

[Gráfico de la corrida](../informe/evidencias/uniform.png)
