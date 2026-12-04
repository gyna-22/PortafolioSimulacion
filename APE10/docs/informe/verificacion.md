# Verificación técnica

## Reproducción de la corrida académica

La revisión cubre las actividades y los resultados exigidos en las secciones 5–8 de la guía. Se reprodujo la corrida académica con los parámetros predeterminados, 10 000 muestras por distribución, semilla 42 y aceptación-rechazo. Coincidieron las nueve huellas SHA-256 de las muestras, los nueve PNG y los tres CSV de la comparación. También se reprodujo el CSV de convergencia de la Normal y su pendiente log-log de −0,523. El manifiesto registra los parámetros y las versiones del entorno original. [Guía original](../guia-practica.pdf) · [Especificación](../SPEC.md) · [Manifiesto de la corrida](evidencias/corrida.json)

| Requisito | Resultado y evidencia |
|---|---|
| RF-01 a RF-03 · CA-01 a CA-04 | Registro de las nueve distribuciones y 10 000 muestras por defecto en ambos métodos. Las corridas individuales repetidas en orden inverso reproducen exactamente las muestras de la comparación. Se comprobó el soporte y la naturaleza entera de Poisson. Los parámetros y sus motivos están documentados. [Modelos](../matematica/README.md) · [Integración](../../tests/integration/test_academic_run.py) |
| RF-04 y RF-05 · CA-06 y CA-07 | Las fórmulas cerradas, los momentos teóricos y los umbrales de error de la especificación se verifican para las nueve distribuciones. La varianza experimental usa `ddof=1`; el CSV incluye la desviación estándar y los errores. [Resultados](evidencias/resultados.csv) · [Estadística](../matematica/estadistica.md) |
| RF-06 · CA-08 | Los nueve PNG contienen histograma, PDF o PMF, dos medias, título, ejes, leyenda y cuadrícula. La integración reconstruye las barras desde el arreglo aceptado y lee de vuelta los PNG. [Gráficos](informe.md#gráficos-de-las-nueve-distribuciones) · [Integración](../../tests/integration/test_academic_run.py) |
| RF-07 y RF-19 · CA-12 | Comparación e interpretación del efecto de n. El análisis reproducible de Normal usa siete tamaños, 20 repeticiones por tamaño y referencia proporcional a $1/\sqrt n$. [Resultados de convergencia](evidencias/convergencia-normal.csv) · [Gráfico](evidencias/convergencia-normal.png) |
| RF-08, RF-11, RF-12 y RF-23 | Las aplicaciones y los parámetros se explican en la sección Aplicaciones prácticas y en el informe. Se incluyen nueve gráficos y las diez respuestas de control. [Informe](informe.md) · [Pruebas de aplicaciones](../../tests/ui/test_applications.py) |
| RF-09 · CA-09 | La tabla de la guía tiene nueve filas y exactamente cinco columnas. Sus datos coinciden con las columnas correspondientes del CSV ampliado. [Tabla académica](evidencias/tabla-guia.csv) |
| RF-10, RF-17 y RF-20 · CA-10 y CA-11 | Las envolventes se verificaron en pruebas específicas, con casos de cola y extremos. Para la corrida oficial, los conteos cuadran y las nueve tasas experimentales cumplen el umbral de CA-10. La tasa $1/M$ y la referencia del 50 % figuran por separado. [Tasas](evidencias/tasas-de-aceptacion.csv) · [Demostración de las envolventes](../matematica/acceptance_rejection.md) |
| RF-13 | Informe, evidencias y demostración técnica preparados. El video documenta la interfaz anterior. Quedan pendientes el ensayo y la defensa oral. [Informe](informe.md) · [Video](evidencias/demostracion-tecnica.mp4) |
| RF-14 a RF-16 · CA-05 | Tamaño configurable de 100 a 1 000 000, semilla configurable y parámetros independientes, con errores en español. Se ejecutaron pruebas de parámetros no finitos, límites y restricciones cruzadas. [Pruebas de validación](../../tests/core/test_params.py) |
| RF-18 · CA-14 | QtTest verifica la navegación entre las cinco páginas, la conservación de resultados y el manejo de parámetros, gráficos y exportaciones. [Pruebas de interfaz](../../tests/ui/) · [Pruebas de humo](../../tests/test_smoke.py) |
| RF-21, RF-22 y RF-24 · CA-13 y CA-17 | Servicios e interfaz conservan método, parámetros, semilla y procedencia. La muestra de la corrida alimenta estadísticas, interpretación, CSV y PNG. El método directo deja vacías las métricas de aceptación y una envolvente ausente produce un error explícito. [Pruebas de exportación](../../tests/services/test_export.py) · [Pruebas de simulación](../../tests/services/test_simulation.py) |
| RNF-02, RNF-03, RNF-05 y RNF-07 | Se conservaron las dependencias, los contratos y la separación entre registro, modelos, muestreo, estadísticas, gráficos, servicios y páginas. Las versiones de la corrida y los modelos quedan documentados. [Entorno](../../pyproject.toml) · [Plan](../PLAN.md) · [Modelos](../matematica/README.md) |
| RNF-06 | La simulación individual de Normal con PNG y CSV tomó 0,62 s y la comparación académica con nueve PNG y CSV tomó 3,95 s. Se midieron el cómputo y la exportación en el entorno de la corrida académica. [Mediciones](evidencias/corrida.json) |

## Verificación de escritorio y dependencias

- En Linux, la aplicación PySide6 superó 349 pruebas con Python 3.11, 3.12 y 3.13 en la verificación de escritorio registrada. Cada entorno pasó Ruff check, Ruff format y pip check. El arranque con `python app.py` se comprobó en Wayland.
- En la verificación actual, Linux con Python 3.13.18 superó las 349 pruebas, `ruff check .`, `ruff format --check .` y `pip check`. El comando `python app.py` se comprobó con Qt en modo `offscreen`. La ejecución nativa de Windows sigue pendiente. [Comandos de prueba](../../README.md#pruebas-automatizadas) · [Flujo de CI](../../.github/workflows/ci.yml)
- La versión anterior que produjo las evidencias académicas superó 351 pruebas en Linux con Python 3.11.18, 3.12.16 y 3.13.18. Cada entorno pasó también Ruff check, Ruff format y pip check.

## Regresiones cubiertas

- La envolvente geométrica de Poisson evalúa $\log f-\log g$ en el máximo analítico y sus vecinos con las mismas funciones usadas por el muestreador. Esto corrige el rechazo de un parámetro válido cerca de $\lambda=10^{-6}$ por diferencias de redondeo. [Pruebas de Poisson](../../tests/distributions/test_poisson.py)
- El motor detiene con un mensaje en español una corrida con al menos 65 536 propuestas consecutivas en lotes íntegramente rechazados. La regresión reproduce una envolvente incompatible que antes podía dejar la operación en un bucle indefinido. Se conserva el tamaño máximo de lote. [Pruebas del motor](../../tests/sampling/test_acceptance_rejection.py)

## Medición de memoria

La aceptación-rechazo limita las propuestas a 65 536 por lote. La medición de Poisson con un millón de muestras registró 2 382 839 propuestas y 8 000 000 bytes para su arreglo de salida. El pico acumulado del proceso, incluidas bibliotecas, figuras, corrida académica y convergencia, fue de 249,5 MiB tras esa prueba. [Mediciones](evidencias/corrida.json)

La confirmación docente sobre el método de la corrida y el tratamiento del 50 % sigue pendiente. [Interpretaciones de la guía](../SPEC.md#7-ambigüedades-de-la-guía-y-propuesta) · [Verificación de la entrega](../TASKS.md)
