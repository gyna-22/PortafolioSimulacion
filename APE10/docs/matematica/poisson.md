# Poisson

Para $k\in\{0,1,\dots\}$ y $\lambda>0$, la masa es $e^{-\lambda}\lambda^k/k!$. Tanto la media como la varianza valen $\lambda$. Se usa `scipy.stats.poisson(mu=lam)` para evaluar la masa y `Generator.poisson(lam)` para generar enteros.

La corrida usa $\lambda=4$ para mostrar un conteo moderado y asimétrico. Un ejemplo es la cantidad de llegadas por intervalo cuando la tasa se mantiene aproximadamente constante y las llegadas son independientes.

Para aceptación-rechazo se usa una geométrica en los enteros no negativos con $p=1/(\lambda+1)$. El cociente de masas satisface $r_{k+1}/r_k=(\lambda+1)/(k+1)$, así que alcanza un máximo en $\lfloor\lambda\rfloor+1$. Cuando $\lambda$ es entero, también hay empate con el entero anterior. Para mantener coherencia numérica con el muestreador y sus log-masas, se evalúa el cociente en ese entero y sus vecinos inmediatos con las mismas funciones utilizadas al aceptar.

[Gráfico de masa y frecuencias relativas](../informe/evidencias/poisson.png)
