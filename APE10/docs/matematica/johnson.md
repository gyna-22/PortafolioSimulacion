# Johnson SU

Si $Z\sim N(0,1)$, se genera $X=\xi+\lambda\sinh((Z-\gamma)/\delta)$, con $\lambda,\delta>0$ y soporte real. SciPy usa `johnsonsu(a=gamma, b=delta, loc=xi, scale=lam)`. Para $z=(x-\xi)/\lambda$, la densidad es $\delta\phi(\gamma+\delta\operatorname{asinh}z)/(\lambda\sqrt{1+z^2})$.

Con $w=e^{1/\delta^2}$ se obtiene
$$
\mu=\xi-\lambda\sqrt{w}\sinh(\gamma/\delta),\qquad
\sigma^2=\frac{\lambda^2}{2}(w-1)(w\cosh(2\gamma/\delta)+1).
$$

La corrida usa $\gamma=-1,\ \delta=1.5,\ \xi=0,\ \lambda=1$. Esta configuración muestra asimetría a la derecha con una envolvente utilizable. Puede modelar desviaciones de latencia con colas amplias.

## Cota con propuesta de Cauchy

La propuesta usa la misma ubicación y escala. Con $t=\operatorname{asinh}(z)$, el cociente queda
$$
\frac{f(x)}{g(x)}=\delta\sqrt{\pi/2}\cosh(t)
  \exp[-(\gamma+\delta t)^2/2].
$$
Al expandir $\cosh(t)=(e^t+e^{-t})/2$, cada término tiene un exponente $h_s(t)=st-(\gamma+\delta t)^2/2$ para $s\in\{-1,1\}$. Su máximo se alcanza cuando $\gamma+\delta t=s/\delta$ y vale $1/(2\delta^2)-s\gamma/\delta$. Por tanto, la suma de ambos máximos acota el cociente:
$$
M_{\mathrm{SU}}=\delta\sqrt{\pi/2}\,e^{1/(2\delta^2)}\cosh(\gamma/\delta).
$$
La cota aplicada da una tasa teórica $1/M_{\mathrm{SU}}$ de aproximadamente 34.61 % con los valores predeterminados. Si la cota supera 100, la aplicación indica que la envolvente está fuera del límite operativo.

[Gráfico de la corrida](../informe/evidencias/johnson.png)
