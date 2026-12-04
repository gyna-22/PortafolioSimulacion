# Triangular

Los parámetros son mínimo $a$, moda $c$ y máximo $b$, con $a\le c\le b$ y $a<b$. En el interior del soporte la densidad crece linealmente hasta $2/(b-a)$ en $c$ y luego decrece. Para $c=a$ se usa solo el tramo decreciente y para $c=b$, solo el creciente.

$$
\mu=(a+b+c)/3,\qquad
\sigma^2=\frac{(a-b)^2+(a-c)^2+(b-c)^2}{36}.
$$

- **Parametrización.** SciPy utiliza `triang(c=(c-a)/(b-a), loc=a, scale=b-a)`. NumPy recibe los extremos y la moda mediante `Generator.triangular(a, c, b)`.
- **Corrida académica.** $a=0,\ c=3,\ b=10$. La moda desplazada ilustra una estimación de tiempo asimétrica.
- **Aceptación-rechazo.** La propuesta uniforme tiene densidad $1/(b-a)$. La altura máxima de la triangular da $M=2$, incluso con moda en un extremo.
- **Aplicación.** Estimar la duración de una tarea a partir de tiempos mínimo, máximo y más probable.

[Gráfico de la corrida](../informe/evidencias/triangular.png)
