# Guía de defensa · Práctica 10

La aplicación simula nueve distribuciones, compara sus momentos experimentales con los teóricos y muestra cómo cambia el error con el tamaño muestral. La defensa combina una ejecución en la aplicación de escritorio, la lectura de los resultados y la explicación de cómo se eligió cada modelo. [Guía académica, secciones 2, 5 y 8](guia-practica.pdf) · [Informe](informe/informe.md)

## Secuencia de la demostración

Activa el entorno virtual, inicia la aplicación y abre el informe y los CSV. Para la corrida académica usa 10 000 muestras por distribución, semilla 42 y los parámetros predeterminados. [Ejecución local](../README.md#ejecución) · [Tabla académica](informe/evidencias/tabla-guia.csv)

1. En **Simulación individual**, ejecuta Triangular con **Generación directa**. Explica el mínimo, la moda y el máximo, la condición $a\le c\le b$, el histograma y las dos medias. Al volver a la página se conserva la última corrida.
2. En **Comparación general**, elige **Aceptación-rechazo** y pulsa **Ejecutar las nueve**. Compara la tabla de la guía con la tabla ampliada y muestra el gráfico de Poisson. Explica la función de masa de probabilidad y su relación con los conteos.
3. En **Aceptación-rechazo**, ejecuta Triangular y contrasta sus 10 000 aceptaciones y 20 280 propuestas con la tasa teórica. Usa Johnson SU para explicar cómo cambia la tasa al cambiar la envolvente.
4. En **Aplicaciones prácticas**, muestra cómo Erlang modela una espera por etapas y Gamma una duración positiva con forma fraccionaria. Usa la varianza de Gamma en el informe para explicar el error experimental y `ddof=1`.
5. En **Análisis de convergencia**, ejecuta Normal mediante aceptación-rechazo con los siete tamaños predeterminados y 20 réplicas. Interpreta la referencia $1/\sqrt{n}$. Exporta el CSV desde la comparación e identifica el método, la semilla, los parámetros y las tasas.

Si el tiempo es breve, prepara la comparación completa y ejecuta en vivo la simulación individual y el cálculo de la tasa. Lleva los datos y gráficos exportados como respaldo de la corrida. [Gráficos y resultados](informe/informe.md#resultados)

## Arquitectura y flujo de ejecución

1. `app.py` abre la ventana Qt y su navegación lateral por las cinco páginas. Los controles obtienen las distribuciones del registro y construyen los campos con `ParamSpec`. Cada módulo declara una implementación de `Distribution` con momentos, soporte, generador y envolvente cuando aplica.
2. `services/simulation.py` valida los datos y obtiene un generador NumPy con `SeedSequence`. Los flujos se separan por distribución, método y, en convergencia, por tamaño y réplica. La misma configuración en el mismo entorno reproduce las muestras y mantiene su independencia del orden de ejecución.
3. El servicio usa generación directa o ejecuta el motor de aceptación-rechazo. Devuelve un `SimulationResult` con muestras, método, parámetros, semilla y resultados estadísticos. Las tasas se adjuntan para aceptación-rechazo.
4. Los módulos de estadísticas, gráficos y exportación consumen el resultado. Cada página conserva la última corrida mientras la ventana permanece abierta. Así el CSV, el histograma, las medias y la interpretación se refieren a las mismas muestras. [Arquitectura y contratos](PLAN.md#2-arquitectura)

## Fundamentos matemáticos

- La densidad continua se integra para calcular probabilidades y el área total del histograma normalizado es uno antes de cualquier recorte visual. En Poisson la PMF asigna probabilidad a cada entero y las barras indican frecuencias relativas. La CDF $F(x)=P(X\le x)$ se aplica a ambos tipos.
- Se calculan $\bar{x}=\sum_i x_i/n$, $s^2=\sum_i(x_i-\bar{x})^2/(n-1)$ y $s=\sqrt{s^2}$. Los valores teóricos dependen de los parámetros del modelo. Para muestras independientes e idénticamente distribuidas con varianza finita, el error estándar de la media es $\sigma/\sqrt{n}$.
- Uniforme y Triangular tienen soporte acotado por sus extremos. Beta describe proporciones entre 0 y 1. Erlang es Gamma con forma entera y Exponencial corresponde a forma 1. Poisson modela conteos. Johnson SU transforma una Normal y admite asimetría. Normal permite modelar variaciones aproximadamente simétricas. [Fórmulas, parámetros y aplicaciones por modelo](matematica/README.md)

## Aceptación-rechazo y resultados

Sean $f$ el objetivo, $g$ la propuesta y $M$ una cota tal que $f(x)\le M g(x)$. Se generan $X\sim g$ y $U\sim U(0,1)$ de forma independiente. Se acepta $X$ si $\log U<\log f(X)-\log g(X)-\log M$. Integrar o sumar la probabilidad conjunta de propuesta y aceptación da $1/M$. Al condicionar en la aceptación se recupera el objetivo $f$. El muestreador limita el tamaño de los lotes y cuenta hasta la última aceptación requerida. [Algoritmo](matematica/acceptance_rejection.md) · [Cota de Johnson SU](matematica/johnson.md)

La tasa observada es aceptadas sobre propuestas. En la corrida oficial, Triangular dio 49,31 % y Exponencial 50,11 %, ambas con tasa teórica de 50 %. Johnson SU dio 34,50 % frente a 34,61 % teórico. Las diferencias deben leerse en puntos porcentuales. El 50 % es la referencia solicitada en la guía y cada envolvente tiene su propia tasa $1/M$. La interpretación del método oficial y de esta referencia se confirmará con el docente. [Tasas y conteos](informe/evidencias/tasas-de-aceptacion.csv)

La varianza experimental de Gamma fue 10,390260 frente a 10. En Normal, el error absoluto medio de la media bajó de 0,856540 a 0,022061 entre 100 y 100 000 muestras en 20 réplicas por tamaño. La pendiente log-log de −0,523 es cercana a −0,5. El resultado ilustra una tendencia promedio. [Comparación y convergencia](informe/informe.md#influencia-del-tamaño-de-muestra)

## Preguntas de control y respuestas breves

| Pregunta | Respuesta para preparar la exposición |
|---|---|
| 1 · ¿PDF frente a CDF? | La PDF describe densidad local. Su integral sobre un intervalo da una probabilidad. La CDF da $P(X\le x)$ para variables discretas y continuas. |
| 2 · ¿Qué representa la esperanza? | Es la media ponderada por probabilidades. Con las condiciones de la ley de los grandes números, el promedio de la muestra se aproxima a ella. |
| 3 · ¿Qué informa la varianza? | La dispersión cuadrática respecto de la media. Su raíz, la desviación estándar, recupera las unidades originales. |
| 4 · ¿Qué distingue una variable discreta de una continua? | La discreta toma valores de un conjunto contable y puede dar masa positiva a un punto. En los modelos continuos con densidad, la probabilidad de un punto es cero. |
| 5 · ¿Media teórica frente a experimental? | La primera depende del modelo y sus parámetros. La segunda es el promedio de la muestra generada. |
| 6 · ¿Por qué difieren de la teoría las estimaciones? | Los valores y frecuencias de una muestra finita fluctúan por azar. Fijar la semilla reproduce esa realización. |
| 7 · ¿Qué pasa con la precisión al aumentar n? | El error estándar de la media cae como $1/\sqrt{n}$. Cuadruplicar n lo reduce a la mitad bajo las hipótesis anteriores. |
| 8 · ¿Dónde usar Poisson? | Para modelar llegadas a un servidor por intervalo o errores por unidad transmitida cuando la intensidad es estable y los eventos cumplen las hipótesis del proceso. |
| 9 · ¿Qué ventajas ofrece Normal? | Dos parámetros describen centro y dispersión. Su simetría facilita interpretación y aproxima sumas y medias bajo las condiciones del teorema central del límite. |
| 10 · ¿Por qué elegir el modelo según el fenómeno? | El soporte, la forma, las colas y el mecanismo de generación deben reflejar el fenómeno. Por ejemplo, para llegadas por intervalo importa usar conteos enteros. |

## Preguntas sobre la implementación

- **¿Qué ocurre si un parámetro válido carece de envolvente?** El servicio informa el problema al seleccionar aceptación-rechazo. La generación directa sigue disponible. Un ejemplo es Beta con $\alpha<1$ y la propuesta uniforme prevista.
- **¿Por qué usar logaritmos?** Permiten comparar la probabilidad de aceptación sin dividir densidades muy pequeñas que pueden redondearse a cero.
- **¿Cómo se comprueba que la evidencia pertenece a la misma corrida?** Los consumidores usan los mismos resultados y el manifiesto conserva las huellas SHA-256 de los nueve arreglos. El informe documenta su reproducción con los parámetros y versiones de la corrida.
- **¿Por qué son distintas dos corridas con la misma semilla y métodos diferentes?** Cada método usa un flujo separado y un algoritmo distinto. La igualdad exacta se comprueba para la misma configuración, incluido el método.
- **¿Por qué usar $n-1$ en la varianza experimental?** Estimar la media desde la misma muestra consume un grado de libertad. Con $n-1$, la varianza muestral estima sin sesgo la varianza poblacional bajo muestreo independiente e idénticamente distribuido.

## Preparación de la defensa

Practica la secuencia de demostración y las respuestas de control. Confirma con el docente el formato y la duración de la exposición. Prepara los gráficos y CSV de respaldo por si la ejecución en vivo no está disponible. [Evaluación de la práctica](guia-practica.pdf) · [Informe y evidencias](informe/README.md)
