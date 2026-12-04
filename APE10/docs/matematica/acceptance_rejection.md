# Aceptación-rechazo

Sean $f$ el objetivo, $g$ la propuesta y $M$ una cota con $f(x)\le M g(x)$. Se extraen $X\sim g$ y $U\sim U(0,1)$ independientes. Se acepta si $\log U < \log f(X)-\log g(X)-\log M$. El motor evalúa PDF para variables continuas y PMF para Poisson.

La probabilidad de aceptación en un conjunto $A$ es $\int_A f(x)/M\,dx$, o su suma discreta. Al tomar todo el soporte resulta $p=1/M$. La distribución condicional de los puntos aceptados es $f$. Para $n$ aceptaciones se esperan $nM$ propuestas.

El motor trabaja en lotes de hasta 65 536. El conteo termina en la propuesta de la última aceptación y la tasa observada se informa como $n/N$. La comparación con $1/M$ usa una tolerancia de muestreo aproximada porque $N$ es aleatorio. Si se acumulan 65 536 propuestas consecutivas sin ninguna aceptación en lotes completos, se informa el fallo de progreso. Bajo el modelo válido con $M\le100$, la probabilidad de tal racha está acotada por $0.99^{65536}$.

El 50 % de la guía es una referencia académica. En la corrida, las envolventes de Triangular y Exponencial dan $1/M=50\%$, mientras cada otra distribución tiene la tasa de su propia envolvente.

[Tasas y conteos](../informe/evidencias/tasas-de-aceptacion.csv)
