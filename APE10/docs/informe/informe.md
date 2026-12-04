# Práctica 10 · Análisis y generación computacional de distribuciones de probabilidad

**Universidad Nacional de Loja · FEIRNNR · Computación**  
**Simulación · quinto ciclo · Unidad U2**  
**Guía Nro. 010 · Docente José O. Guamán Q.**

## Objetivo

Generar muestras reproducibles de las nueve distribuciones en Python, calcular su media, varianza y desviación estándar, y comparar esos resultados con las propiedades de cada modelo. Representar las muestras con histogramas y funciones de densidad o de masa. Analizar el efecto del tamaño muestral y relacionar cada modelo con una aplicación en Computación. [Guía académica](../guia-practica.pdf)

## Procedimiento

1. Se validaron los parámetros y se generaron **10 000 muestras aceptadas por distribución** con semilla **42** y parámetros predeterminados. La corrida usa aceptación-rechazo como interpretación conservadora de la guía, pendiente de confirmación docente.
2. Se calcularon la media, la varianza y la desviación estándar teóricas y experimentales. La varianza experimental usa `ddof=1`. Se contabilizaron las propuestas hasta la última aceptación.
3. Se construyeron las tablas y los gráficos a partir de la misma colección de muestras. Cada gráfico continuo usa un histograma normalizado y su PDF. Poisson usa frecuencias relativas de ancho uno y su PMF.
4. Se ejecutó un experimento adicional de convergencia con la Normal y 20 réplicas por tamaño. Se registraron los parámetros, las versiones de las librerías y la huella SHA-256 del arreglo de muestras de cada distribución.

Los módulos de muestreo, estadística, gráficos y exportación usan NumPy, SciPy, Matplotlib y Pandas. La aplicación de escritorio Qt permite ejecutar y revisar las corridas. [Configuración, versiones y huellas](evidencias/corrida.json)

## Parámetros de la corrida

| Distribución | Parámetros | Justificación |
|---|---|---|
| Uniforme | $a=0$, $b=10$ | Intervalo de escala fácil de comprobar. |
| Beta | $\alpha=2$, $\beta=5$ | Proporciones con asimetría a la derecha. |
| Erlang | $k=3$, $\lambda=0.5$ | Tres etapas de espera de igual tasa. |
| Triangular | $a=0$, $c=3$, $b=10$ | Estimación de tres puntos con moda desplazada. |
| Exponencial | $\lambda=0.5$ | Espera media de dos unidades. |
| Gamma | $k=2.5$, $\theta=2$ | Forma fraccionaria para una duración positiva. |
| Poisson | $\lambda=4$ | Conteo moderado con asimetría visible. |
| Johnson SU | $\gamma=-1$, $\delta=1.5$, $\xi=0$, $\lambda=1$ | Asimetría positiva y cota de Cauchy utilizable. |
| Normal | $\mu=50$, $\sigma=10$ | Variación simétrica alrededor de una latencia de referencia. |

Las fórmulas, la parametrización de SciPy y las envolventes se detallan en el [índice matemático](../matematica/README.md).

## Resultados

### Tabla comparativa de la guía

| Distribución | Media teórica | Media experimental | Varianza teórica | Varianza experimental |
|---|---:|---:|---:|---:|
| Uniforme | 5.000000 | 4.987407 | 8.333333 | 8.241429 |
| Beta | 0.285714 | 0.286680 | 0.025510 | 0.025236 |
| Erlang | 6.000000 | 6.034641 | 12.000000 | 12.137790 |
| Triangular | 4.333333 | 4.342589 | 4.388889 | 4.403655 |
| Exponencial | 2.000000 | 1.967350 | 4.000000 | 3.839897 |
| Gamma | 5.000000 | 5.032518 | 10.000000 | 10.390260 |
| Poisson | 4.000000 | 4.020300 | 4.000000 | 3.922480 |
| Johnson SU | 0.895623 | 0.900258 | 1.165109 | 1.158976 |
| Normal | 50.000000 | 50.094817 | 100.000000 | 99.741538 |

La tabla ampliada incluye las desviaciones estándar teóricas y experimentales, los errores, el método, los parámetros y los conteos. Por ejemplo, la varianza Gamma quedó 3.90 % por encima de la teórica y la Exponencial quedó 4.00 % por debajo. Esas diferencias corresponden a esta corrida finita. [CSV de la guía](evidencias/tabla-guia.csv) · [CSV ampliado](evidencias/resultados.csv)

### Aceptación y referencia académica

Cada fila registra 10 000 aceptaciones. La tasa teórica es $1/M$ y la referencia de la guía es 50 % para todas las filas. Las diferencias se expresan en puntos porcentuales.

| Distribución | Propuestas | Tasa experimental | Tasa teórica $1/M$ | Diferencia experimental frente al 50 % |
|---|---:|---:|---:|---:|
| Uniforme | 10 000 | 100.00 % | 100.00 % | +50.00 pp |
| Beta | 24 595 | 40.66 % | 40.69 % | −9.34 pp |
| Erlang | 18 158 | 55.07 % | 54.73 % | +5.07 pp |
| Triangular | 20 280 | 49.31 % | 50.00 % | −0.69 pp |
| Exponencial | 19 958 | 50.11 % | 50.00 % | +0.11 pp |
| Gamma | 16 719 | 59.81 % | 60.29 % | +9.81 pp |
| Poisson | 23 965 | 41.73 % | 41.93 % | −8.27 pp |
| Johnson SU | 28 987 | 34.50 % | 34.61 % | −15.50 pp |
| Normal | 13 089 | 76.40 % | 76.02 % | +26.40 pp |

El mayor alejamiento de la tasa propia fue el de Triangular, con aproximadamente 0.69 puntos porcentuales. Todas las tasas cumplen la tolerancia de CA-10. Uniforme acepta todas las propuestas porque su objetivo coincide con la propuesta. Triangular y Exponencial coinciden teóricamente con el 50 % con sus envolventes previstas. [CSV de tasas, rechazos y ambas diferencias](evidencias/tasas-de-aceptacion.csv)

### Gráficos de las nueve distribuciones

![Uniforme, histograma y densidad](evidencias/uniform.png)

![Beta, histograma y densidad](evidencias/beta.png)

![Erlang, histograma y densidad](evidencias/erlang.png)

![Triangular, histograma y densidad](evidencias/triangular.png)

![Exponencial, histograma y densidad](evidencias/exponential.png)

![Gamma, histograma y densidad](evidencias/gamma.png)

![Poisson, frecuencias relativas y masa](evidencias/poisson.png)

![Johnson SU, histograma y densidad](evidencias/johnson.png)

![Normal, histograma y densidad](evidencias/normal.png)

### Influencia del tamaño de muestra

En la Normal, el error absoluto medio de la estimación de la media bajó de **0.856540** con 100 muestras a **0.022061** con 100 000. En los mismos tamaños, el error relativo medio de la varianza bajó de **10.02 %** a **0.32 %**. El ajuste log-log de la media dio una pendiente de **−0.523**, cercana a la referencia asintótica de **−0.5**. Esta tendencia se interpreta sobre réplicas y permite fluctuaciones en otras corridas. [CSV de convergencia](evidencias/convergencia-normal.csv)

![Convergencia de media y varianza para la Normal](evidencias/convergencia-normal.png)

## Aplicaciones en Computación

### Validación y muestreo acotado

La validación común exige una semilla entera no negativa, entre 100 y 1 000 000 muestras por corrida y parámetros reales finitos en los límites declarados. Uniforme y Triangular requieren un ancho de intervalo de al menos $10^{-6}$. En Triangular la moda puede coincidir con un extremo. Ambas distribuciones permiten comprobar visualmente el soporte y la forma del histograma.

La Uniforme obtuvo una media de 4.987407 frente a 5. En la Triangular fue 4.342589 frente a 4.333333. Ambas diferencias son pequeñas en comparación con la dispersión de su muestra. La Uniforme puede repartir reintentos en una ventana y la Triangular puede representar una estimación mínima, máxima y más probable de la duración de una tarea. [Uniforme](../matematica/uniform.md) · [Triangular](../matematica/triangular.md)

### Beta, Johnson SU y aceptación-rechazo

Beta modela una proporción en un intervalo acotado, como la de aciertos de una caché. Johnson SU ajusta asimetría y colas con soporte real, por ejemplo para modelar desviaciones de latencia. En la corrida, Beta obtuvo 40.66 % de aceptación frente a 40.69 % teórico. Johnson SU obtuvo 34.50 % frente a 34.61 %. Sus propuestas y cotas explican esas diferencias con la referencia académica.

Se evaluó la aceptación en escala logarítmica y se contaron las propuestas hasta la 10 000.ª aceptación. El tamaño de lote acota la memoria de trabajo. El motor señala una envolvente numéricamente incompatible o la falta prolongada de progreso. [Beta](../matematica/beta.md) · [Johnson SU y su cota](../matematica/johnson.md) · [Algoritmo](../matematica/acceptance_rejection.md)

### Erlang, Gamma y estadística experimental

Con tres etapas independientes de tasa 0.5, Erlang representa un proceso de espera en etapas. Gamma con forma 2.5 y escala 2 describe una duración positiva asimétrica sin atribuirle un número entero de etapas. La media experimental de Erlang fue 6.034641 frente a 6. La varianza experimental de Gamma fue 10.390260 frente a 10.

La varianza experimental usa `ddof=1`. La desviación estándar recupera las unidades originales. El informe compara los tres estadísticos y las tolerancias se aplican con semilla fija. [Erlang](../matematica/erlang.md) · [Gamma](../matematica/gamma.md) · [Resumen estadístico](../matematica/estadistica.md)

### Exponencial, Poisson y visualización

Exponencial mide el intervalo entre llegadas independientes a tasa constante. Poisson estima cuántas llegadas ocurren dentro de un intervalo fijo. Con los parámetros de la corrida, Exponencial obtuvo una tasa de aceptación del 50.11 % frente a 50 % teórico. En Poisson, la media experimental fue 4.020300 frente a 4 y la tasa fue 41.73 % frente a 41.93 %.

Cada figura continua usa un histograma normalizado y la PDF. Poisson usa barras por entero de ancho uno y puntos para la PMF. Las líneas de las medias conservan estilos distintos aun cuando sus posiciones son cercanas. [Exponencial](../matematica/exponential.md) · [Poisson](../matematica/poisson.md)

### Normal, convergencia y evidencias

La Normal con media 50 y desviación estándar 10 representa variaciones de latencia aproximadamente simétricas. En la corrida oficial obtuvo una media de 50.094817 y una varianza de 99.741538, cercanas a 50 y 100. La tabla y los archivos PNG se construyeron a partir de la misma colección de resultados.

En el experimento de convergencia de la Normal se realizaron 20 réplicas por tamaño mediante aceptación-rechazo. El error absoluto medio bajó de 0.856540 a 0.022061 entre 100 y 100 000 muestras. La pendiente log-log de −0.523 se aproxima a −0.5. El error relativo medio de la varianza pasó de 10.02 % a 0.32 %. [Normal](../matematica/normal.md) · [Datos de convergencia](evidencias/convergencia-normal.csv)

## Preguntas de control

**1. ¿Cuál es la diferencia entre una función de densidad y una función de distribución acumulada?** La PDF describe densidad local y su integral en un intervalo da la probabilidad de caer allí. La CDF da directamente $F(x)=P(X\le x)$ y existe también para variables discretas. Cuando la distribución tiene densidad, se puede recuperar la PDF derivando la CDF casi en todas partes.

**2. ¿Qué representa la esperanza matemática de una variable aleatoria?** Es su media ponderada por las probabilidades, expresada como suma en el caso discreto o integral para una variable con densidad. Con las condiciones usuales de la ley de los grandes números, es el valor al que se acerca el promedio de observaciones independientes e idénticamente distribuidas.

**3. ¿Qué información proporciona la varianza sobre el comportamiento de una distribución?** Mide la dispersión cuadrática respecto de la esperanza. Un valor mayor indica que las observaciones típicamente se separan más del centro bajo esa medida. Su unidad es el cuadrado de la variable.

**4. ¿Cuál es la diferencia entre una variable discreta y una continua?** Una variable discreta toma valores de un conjunto contable y puede asignar probabilidad positiva a un valor concreto. Una variable con densidad continua distribuye la probabilidad sobre intervalos. Cada punto aislado tiene probabilidad cero.

**5. ¿Qué diferencia existe entre la media teórica y la media experimental?** La media teórica es la esperanza del modelo y depende de sus parámetros. La experimental es el promedio de las observaciones de una corrida. Es una estimación que cambia con la muestra.

**6. ¿Por qué los resultados de la generación aleatoria no coinciden exactamente con los teóricos?** Una muestra finita asigna frecuencias aleatorias a distintas regiones del soporte. Las diferencias se deben a la variabilidad de esos conteos y valores. La semilla fija reproduce esa realización y permite compararla con la teoría.

**7. ¿Qué sucede con la precisión de las estimaciones cuando aumenta el número de muestras?** Para observaciones independientes de una misma distribución con varianza finita, el error estándar de la media baja como $\sigma/\sqrt{n}$. Cuadruplicar el tamaño reduce a la mitad ese error estándar. Una realización aislada todavía puede alejarse más del valor teórico por azar.

**8. ¿En qué situaciones reales de Computación se puede utilizar Poisson?** En el conteo de llegadas a un servidor en un segundo, fallos en un intervalo de operación o errores por unidad transmitida, cuando la tasa por unidad es aproximadamente constante y los eventos se comportan de forma independiente.

**9. ¿Qué ventajas ofrece la distribución normal en el modelado de fenómenos aleatorios?** Media y desviación estándar describen su centro y dispersión con dos parámetros. Es simétrica, sus probabilidades se calculan con herramientas ampliamente disponibles y sirve de aproximación para muchas sumas o medias bajo las condiciones del teorema central del límite.

**10. ¿Por qué no todas las distribuciones son apropiadas para cualquier fenómeno?** El soporte, el mecanismo que produce la variable, la asimetría y las colas determinan qué modelos son plausibles. Para un conteo importan los enteros no negativos. Para una proporción, el intervalo unitario. Para tiempos de espera, la forma y el soporte deben ser coherentes con el proceso simulado.

## Conclusiones

- Python generó 10 000 muestras reproducibles para cada uno de los nueve modelos. Las medias y varianzas experimentales cumplieron las tolerancias acordadas y el CSV registró también ambas desviaciones estándar. Por ejemplo, Poisson obtuvo una media de 4.020300 y una varianza de 3.922480 frente a 4 en ambas medidas teóricas.
- Los histogramas normalizados y las PDF muestran la forma y dispersión de las ocho distribuciones continuas. Las barras centradas en enteros y la PMF muestran el patrón discreto de Poisson. Las líneas verticales permiten ubicar las dos medias sobre cada gráfico.
- Las nueve tasas experimentales quedaron dentro de la tolerancia frente a su respectivo $1/M$. La Triangular y la Exponencial tienen una tasa teórica del 50 % con sus envolventes predeterminadas. Se registró la comparación con esa referencia académica para las nueve.
- En la Normal, el error absoluto medio de la media se redujo de 0.856540 a 0.022061 entre 100 y 100 000 observaciones. Esa tendencia explica por qué una muestra mayor suele acercar la estimación al valor teórico.
- La elección del modelo depende del fenómeno y su soporte. Poisson permite simular el conteo de llegadas por intervalo y Exponencial el tiempo entre ellas bajo tasa constante. Para proporciones de acierto se empleó Beta como ejemplo de soporte acotado.

## Reproducción y demostración

Para reproducir los resultados en la aplicación de escritorio, ejecuta `python app.py`, abre **Comparación general** y selecciona **Aceptación-rechazo**, **10 000 muestras** y **semilla 42**. Para verificar el material de entrega, abre `python` desde la raíz con el entorno virtual activado y ejecuta el siguiente bloque. Escribe en una carpeta de reproducción independiente y contrasta las muestras con el manifiesto. Usa las mismas versiones y plataforma del manifiesto para comparar las huellas.

```python
import hashlib
import json
from pathlib import Path
from tempfile import mkdtemp

from simulador.services.comparison import ACCEPTANCE_COLUMNS, extended_table, guide_table, run_all
from simulador.services.export import save_all

evidence = Path("docs/informe/evidencias")
manifest = json.loads((evidence / "corrida.json").read_text(encoding="utf-8"))
results = run_all(10_000, 42, method="acceptance_rejection")
for result, record in zip(results, manifest["distribuciones"], strict=True):
    assert result.dist_id == record["distribucion"] and result.params == record["parametros"]
    sample_bytes = result.samples.astype(record["dtype_para_huella"], copy=False).tobytes()
    assert hashlib.sha256(sample_bytes).hexdigest() == record["sha256_muestras"], result.dist_id

output = Path(mkdtemp(prefix="practica10-corrida-"))
save_all(results, output)
guide_table(results).to_csv(output / "tabla-guia.csv", index=False)
extended_table(results)[["Distribución", *ACCEPTANCE_COLUMNS]].to_csv(
    output / "tasas-de-aceptacion.csv", index=False
)
print(output)
```

El video técnico de 1 min 36 s y las capturas documentan la interfaz anterior. El video conserva la narración sintética y el gráfico de Poisson de la corrida académica. Para preparar la defensa, usa la aplicación de escritorio. Queda por confirmar con el docente la interpretación del método de la corrida y el tratamiento del 50 % de referencia. [Video técnico](evidencias/demostracion-tecnica.mp4) · [Guía de defensa](../DEFENSA.md) · [Verificación técnica](verificacion.md)

## Declaración de asistencia

Se utilizó asistencia de inteligencia artificial en la documentación del proyecto. El formato de declaración queda sujeto al criterio de la asignatura.

## Referencias

- [Guía de Actividades Práctico-Experimentales Nro. 010](../guia-practica.pdf), Universidad Nacional de Loja, asignatura Simulación.
- [Especificación](../SPEC.md) y [plan técnico](../PLAN.md) del proyecto.
