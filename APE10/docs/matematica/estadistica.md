# Resumen estadístico y convergencia

La media experimental se calcula con $\bar{x}=\sum x_i/n$. La varianza muestral es $s^2=\sum_i(x_i-\bar{x})^2/(n-1)$ con `ddof=1`, y $s=\sqrt{s^2}$. Para muestras i.i.d. con varianza finita, $s^2$ estima insesgadamente la varianza poblacional. La desviación estándar muestral puede presentar sesgo. Con una observación se informa la media y se dejan ausentes las medidas de dispersión.

Para la media, $\operatorname{Var}(\bar X)=\sigma^2/n$. El análisis de convergencia promedia errores absolutos de la media y errores relativos de la varianza en réplicas independientes. Para una media normal, o asintóticamente bajo las hipótesis del teorema central del límite, $E|\bar X-\mu|$ se aproxima por $\sigma\sqrt{2/\pi}/\sqrt n$. Las réplicas individuales fluctúan y la tendencia global es la que se contrasta.

El error relativo divide por el valor teórico en valor absoluto. Si este vale cero, se marca ausente. El indicador $z=(\bar{x}-\mu)/(\sigma/\sqrt n)$ expresa errores estándar respecto de la media teórica. La lectura de cercanía a dos errores estándar es descriptiva.

[Tabla ampliada](../informe/evidencias/resultados.csv) · [Experimento de convergencia](../informe/evidencias/convergencia-normal.csv)
