# Especificación de la Práctica 10

Asignatura Simulación · Ciclo 5 · UNL (FEIRNNR, Computación) · Guía Nro. 010 (docente: J. O. Guamán Q.).
[Diseño técnico](PLAN.md) · [Verificación de la entrega](TASKS.md)

## 1. Objetivo y alcance

**Objetivo.** Aplicación interactiva en Python (interfaz de escritorio PySide6 en español) que genera, grafica, compara y analiza estadísticamente nueve distribuciones: Uniforme, Beta, Erlang, Triangular, Exponencial, Gamma, Poisson, Johnson y Normal.

**Dentro del alcance:** generación directa y por aceptación-rechazo con semilla fija, estadísticas teóricas vs. experimentales, gráficos, tabla comparativa, efecto del tamaño de muestra, aplicaciones en Computación, tasas de aceptación, exportación PNG/CSV, informe y video de la guía.

**Fuera de alcance:** bases de datos, microservicios, frontend independiente, autenticación, despliegue en nube, pruebas de bondad de ajuste (KS, χ²), otras distribuciones, servicios externos.

La entrega consiste en una única aplicación de escritorio con sus pruebas, documentación y evidencias académicas.

## 2. Convenciones de este documento

Las etiquetas identifican el origen de cada requerimiento.

| Etiqueta | Significado |
|---|---|
| **[G]** | Exigido literalmente por la guía Nro. 010 (sección indicada). |
| **[E]** | Requerimiento de la aplicación. |
| **[P]** | Decisión técnica adoptada para cumplir los requerimientos. |

## 3. Requerimientos funcionales

| ID | Requerimiento | Origen |
|---|---|---|
| RF-01 | Generar 10 000 muestras aleatorias por cada una de las nueve distribuciones (Act. 1). | [G] §5 Act.1 |
| RF-02 | Usar parámetros adecuados por distribución, **documentados y justificados** (Act. 1; Resultados: "descripción de los parámetros utilizados"). | [G] §5 Act.1, §6 |
| RF-03 | Usar una **semilla fija** para reproducibilidad (Act. 1). | [G] §5 Act.1 |
| RF-04 | Calcular media, varianza y desviación estándar **experimentales** (Act. 2). | [G] §5 Act.2 |
| RF-05 | Obtener valores **teóricos** por propiedades matemáticas o funciones de SciPy (Act. 2). | [G] §5 Act.2 |
| RF-06 | Un gráfico por distribución con: histograma; curva PDF teórica (continuas); PMF (Poisson); línea vertical de media experimental; línea vertical de media teórica; título, ejes, leyenda y cuadrícula; histograma normalizado en continuas (Act. 3). | [G] §5 Act.3 |
| RF-07 | Comparar resultados experimentales vs. teóricos, identificar diferencias y explicar la influencia del tamaño de muestra (Act. 4). | [G] §5 Act.4 |
| RF-08 | Describir al menos una aplicación práctica de cada distribución en Computación/sistemas informáticos (Act. 5). | [G] §5 Act.5 |
| RF-09 | Tabla comparativa de las nueve distribuciones con media teórica, media experimental, varianza teórica y varianza experimental. | [G] §6 |
| RF-10 | Registrar las **tasas de aceptación** (algoritmo ACEPTACION_RECHAZO) y compararlas con la eficiencia teórica del 50 % (ver AMB-01/02). | [G] §5, §6 |
| RF-11 | Presentar nueve gráficos, código documentado, descripción de parámetros, análisis e interpretación de resultados y aplicaciones. | [G] §6 |
| RF-12 | Responder las 10 preguntas de control (en el informe). | [G] §7 |
| RF-13 | Entregar informe (estructura, procedimiento, resultados, evidencias, conclusiones) y video/exposición de demostración. | [G] §8 |
| RF-14 | Cantidad de muestras configurable (default 10 000; rango 100–1 000 000). | [E] |
| RF-15 | Semilla configurable (default 42); mismos datos con la misma semilla. | [E] |
| RF-16 | Parámetros independientes y configurables por distribución, con validación de restricciones matemáticas y mensajes en español. | [E] |
| RF-17 | Tabla ampliada: añade método de generación, desviación estándar teórica/experimental, errores absolutos y relativos, tasas teórica (1/M) y experimental, y diferencias en puntos porcentuales con 1/M y con la referencia del 50 %. Las métricas de aceptación-rechazo figuran como no aplicables en corridas directas. | [E]+[P] |
| RF-18 | Interfaz Qt Widgets en español con cinco secciones: Simulación individual, Comparación general, Análisis de convergencia, Aplicaciones prácticas, Aceptación-rechazo. | [E] |
| RF-19 | Análisis de convergencia: tamaños de muestra crecientes, error experimental visualizado e interpretación estadística. | [E] (desarrolla [G] Act.4) |
| RF-20 | Sección Aceptación-rechazo: explicación del algoritmo, propuestas aceptadas/rechazadas, tasa experimental vs. teórica. | [E] |
| RF-21 | Interpretación automática de resultados en texto (plantillas con los valores de la corrida). | [E] (apoya [G] §6) |
| RF-22 | Exportación de gráficos PNG y resultados CSV (por distribución y de la comparación). | [E] |
| RF-23 | Descripción matemática y significado de parámetros visibles en la sección Aplicaciones prácticas. | [E] |
| RF-24 | Seleccionar generación directa o por aceptación-rechazo en simulación, comparación y convergencia. Las estadísticas experimentales, tablas, histogramas, interpretaciones y exportaciones de cada corrida usan las muestras del método elegido. Registrar el método, la semilla, los parámetros y, cuando corresponda, la envolvente, los conteos y las tasas. Mostrar un error en español si el método elegido carece de una envolvente válida. | [E]+[P] |

## 4. Requerimientos no funcionales

| ID | Requerimiento | Origen |
|---|---|---|
| RNF-01 | Ejecución local en Linux y Windows (Python ≥ 3.11); CI en ambos sistemas. | [E] |
| RNF-02 | Stack: Python, NumPy, SciPy, Matplotlib, Pandas (los cuatro paquetes exigidos por [G] §4) + PySide6-Essentials, Pytest y Ruff. | [G]+[E] |
| RNF-03 | Reproducibilidad: mismos método, semilla, parámetros, tamaño y entorno de ejecución ⇒ resultados idénticos. Registrar las versiones de librerías para la corrida académica. | [G]+[E] |
| RNF-04 | Calidad: `ruff check` y `ruff format --check` sin errores; `pytest` verde en CI. | [E] |
| RNF-05 | Arquitectura modular con contratos comunes, registro automático y dobles para probar los servicios. | [E] |
| RNF-06 | Interfaz minimalista, consistente, sin animaciones decorativas; tiempo de simulación individual < 3 s con n = 10 000 y < 15 s la comparación de las nueve. | [E]+[P] |
| RNF-07 | Código documentado (docstrings en español) y documentación matemática en `docs/matematica/`. | [G] §6 |

## 5. Restricciones

- Sin bases de datos, microservicios, frameworks frontend independientes ni servicios externos.
- La interfaz es una aplicación de escritorio Python con Qt Widgets. Matplotlib usa QtAgg para los lienzos de la ventana y Agg para las figuras exportables y las pruebas de dominio.
- Generación principal con `numpy.random.Generator`; teoría con SciPy (`scipy.stats`) y fórmulas cerradas verificadas contra SciPy.
- Los identificadores de código y archivos van en inglés; interfaz, docstrings y documentación en español [P].

## 6. Criterios de aceptación verificables

| ID | Criterio | Verificación |
|---|---|---|
| CA-01 | El registro descubre los módulos que declaran un `DISTRIBUTION` válido, omite los archivos provisionales y falla ante implementaciones inválidas, ids desconocidos o duplicados. La comparación exige los nueve identificadores canónicos. | Pruebas del registro, conformidad e integración. |
| CA-02 | Cada método aplicable devuelve exactamente `n` muestras. Con parámetros predeterminados, las nueve distribuciones admiten aceptación-rechazo y producen 10 000 muestras cada una en la corrida académica. | Pruebas de cantidad por método y de la corrida académica. |
| CA-03 | Mismos método, semilla y argumentos en el mismo entorno ⇒ arreglos idénticos. El orden de ejecución y los otros flujos no alteran la muestra de una distribución. | Pruebas de semillas y flujos con secuencias reproducibles y casos representativos. |
| CA-04 | Toda muestra pertenece al soporte matemático (`support(params)`); Poisson devuelve enteros ≥ 0. | Test de soporte. |
| CA-05 | Los valores no finitos, fuera de los límites numéricos acordados o que violen restricciones como a ≤ c ≤ b se rechazan con un mensaje en español. Los límites válidos se aceptan. | Tests de validación y de extremos por distribución. |
| CA-06 | Media, varianza y σ teóricas coinciden con las fórmulas cerradas de PLAN §5 con tolerancia relativa 1e-12 y tolerancia absoluta documentada para resultados cercanos a cero. | Tests de exactitud teórica. |
| CA-07 | A n=10 000 y semilla 42: \|x̄−μ\| ≤ 4σ/√n y \|s²−σ²\| ≤ 4σ²·√((κ_exc+2)/n) para las nueve distribuciones por defecto (tolerancias derivadas, PLAN §10). | Tests estadísticos con semilla fija. |
| CA-08 | Cada gráfico incluye histograma de la muestra seleccionada, PDF/PMF, dos líneas verticales (media teórica y experimental), título, etiquetas de ejes, leyenda y cuadrícula. El histograma continuo está normalizado y Poisson usa barras de ancho uno. | Test que inspecciona la figura (artistas, textos) y genera PNG válido (firma y dimensiones). |
| CA-09 | La tabla de la guía tiene exactamente las columnas Distribución, Media teórica, Media experimental, Varianza teórica, Varianza experimental y 9 filas. | Test de `guide_table`. |
| CA-10 | Para cada envolvente, f(x) ≤ M·g(x) en una rejilla densa (y para Johnson SU en una malla de parámetros). El motor respeta el límite de lote, conserva conteos exactos y, para la corrida de referencia, la tasa experimental cumple el umbral aproximado \|p̂−1/M\| ≤ 4√(p(1−p)/N). | Pruebas de envolvente, colas, lotes, conteos y tasa. |
| CA-11 | La tabla reporta 1/M y la referencia del 50 % por separado. Con los parámetros predeterminados coinciden para Triangular y Exponencial. Las coincidencias para otros parámetros se determinan mediante 1/M. | Test de la tabla ampliada y de la corrida oficial. |
| CA-12 | El análisis reproducible de convergencia mide la tendencia de los errores medios con n y muestra una referencia asintótica ∝ 1/√n. | Test del servicio con semilla fija; se comprueba la tendencia global. |
| CA-13 | Se exportan CSV (encabezados en español, UTF-8) y PNG por distribución y de la comparación; los archivos se pueden leer de vuelta. | Tests de exportación. |
| CA-14 | La ventana de `python app.py` da acceso a las cinco páginas Qt y se cargan sin excepción con los valores por defecto. | Arranque directo y pruebas de navegación e interacción con QtTest. |
| CA-15 | `pytest` y `ruff` pasan en CI (Linux y Windows). | GitHub Actions. |
| CA-17 | Al elegir aceptación-rechazo, el resultado y sus consumidores usan el mismo arreglo de muestras aceptadas y conservan el método y las tasas en la evidencia. Si falta una envolvente válida, se informa el error sin sustituir el método. La corrida oficial cubre las nueve distribuciones con n=10 000, semilla 42 y parámetros predeterminados. | Tests de simulación, comparación, convergencia, exportación e integración académica. |

## 7. Ambigüedades de la guía y propuesta

| ID | Ambigüedad | Propuesta matemática/técnica [P] | ¿Confirmar con docente? |
|---|---|---|---|
| AMB-01 | "ALGORITMO: ACEPTACION_RECHAZO" aparece como encabezado sin descripción, y §6 pide "registrar las tasas de aceptación y comparar con la eficiencia teórica del 50 %". | La eficiencia teórica del algoritmo es **1/M** para la cota efectiva M ≥ sup f/g. Se registran 1/M, la tasa experimental y las diferencias con 1/M y con la referencia académica del 50 %. Triangular y Exponencial tienen M=2 para sus envolventes previstas. | **Sí** (pendiente) |
| AMB-02 | La guía deja abierto el método que debe producir las 10 000 muestras. | **Interpretación conservadora, pendiente de confirmación docente.** La corrida académica usa aceptación-rechazo, n=10 000, semilla 42 y parámetros predeterminados en las nueve distribuciones, una vez verificadas sus envolventes. Un fallo de envolvente se identifica y se corrige antes de generar la evidencia oficial. La aplicación también ofrece generación directa. | **Sí** (pendiente) |
| AMB-03 | La tabla de §6 solo lista media y varianza; Act. 2 exige también desviación estándar. | Tabla "de la guía" (5 columnas exactas) + tabla ampliada con σ, errores y tasas (RF-17). | No |
| AMB-04 | No se define la varianza experimental (¿ddof=0 o 1?). | `ddof=1` (varianza muestral insesgada), constante única `DDOF=1`; la diferencia con ddof=0 es del orden 1/n (10⁻⁴ relativo con n=10 000). | Opcional |
| AMB-05 | "Johnson" no especifica la variante. | **Johnson SU** (`scipy.stats.johnsonsu`): soporte ℝ, momentos en forma cerrada y asimetría controlable. | No |
| AMB-06 | Erlang y Gamma pueden confundirse. | Erlang(k∈ℕ, λ tasa) = Gamma(k, θ=1/λ); Exponencial = Erlang(k=1). Gamma con k real (2.5) para diferenciarla. | No |
| AMB-07 | "Parámetros adecuados" sin valores. | Defaults justificados en PLAN §5.3. | No |
| AMB-08 | Representación de Poisson: "función de masa" vs. histograma. | Barras de frecuencia relativa (bins de ancho 1 centrados en enteros) + PMF teórica en puntos; el resto, histograma `density=True`. | No |
| AMB-09 | Formato de entrega: "video o exposición" y documento con video. | El informe enlaza la demostración técnica y la guía de defensa. La evaluación admite video o exposición. | Opcional |

## 8. Matriz de trazabilidad con la guía

| Ítem de la guía | Requerimientos | Verificación o evidencia |
|---|---|---|
| §2 Obj. 1 y §5 Act. 1 · Muestras, parámetros y semilla | RF-01 a RF-03, RF-24 | CA-02 a CA-04, CA-17 · [Parámetros de la corrida](informe/informe.md#parámetros-de-la-corrida) |
| §2 Obj. 2 y §5 Act. 2 · Media, varianza y desviación estándar | RF-04, RF-05 | CA-06, CA-07 · [Resultados completos](informe/evidencias/resultados.csv) |
| §2 Obj. 3, §5 Act. 3 y §6 · Nueve gráficos | RF-06, RF-11 | CA-08 · [Gráficos de la corrida](informe/informe.md#gráficos-de-las-nueve-distribuciones) |
| §2 Obj. 4 y §5 Act. 4 · Comparación y efecto del tamaño de muestra | RF-07, RF-19, RF-21 | CA-12 · [Análisis de convergencia](informe/informe.md#influencia-del-tamaño-de-muestra) |
| §2 Obj. 5, §5 Act. 5 y §6 · Aplicaciones en Computación | RF-08, RF-23 | [Aplicaciones analizadas](informe/informe.md#aplicaciones-en-computación) |
| §5 y §6 · Aceptación-rechazo y referencia del 50 % | RF-10, RF-17, RF-20 | CA-10, CA-11 · [Tasas y conteos](informe/evidencias/tasas-de-aceptacion.csv) |
| §6 · Tabla comparativa de las nueve distribuciones | RF-09, RF-17 | CA-09 · [Tabla de la guía](informe/evidencias/tabla-guia.csv) |
| §6 · Código documentado, parámetros y análisis | RF-02, RF-11, RNF-07 | [Diseño técnico](PLAN.md) · [Informe](informe/informe.md) |
| §7 · Diez preguntas de control | RF-12 | [Respuestas](informe/informe.md#preguntas-de-control) |
| §8 · Defensa oral y demostración (4 puntos) | RF-13 | [Guía de defensa](DEFENSA.md) |
| §8 · Implementación (3 puntos) | RF-01 a RF-11 | [Verificación técnica](informe/verificacion.md) |
| §8 · Documento con video (3 puntos) | RF-13 | [Informe y evidencias](informe/README.md) |
| §4 · NumPy, SciPy, Matplotlib y Pandas | RNF-02 | [Dependencias declaradas](../pyproject.toml) |
