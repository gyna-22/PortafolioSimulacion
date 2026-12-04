# Verificación de la entrega académica

La entrega reúne la aplicación de escritorio, las pruebas, la guía original y el informe con los resultados del experimento. Los criterios técnicos se identifican en la especificación. [Requerimientos](SPEC.md) · [Resultados de la verificación](informe/verificacion.md)

## Evidencias verificadas

| Requisito | Evidencia |
|---|---|
| 10 000 muestras por distribución con semilla fija y parámetros justificados | CA-02, CA-03 y CA-17. [Manifiesto](informe/evidencias/corrida.json) · [Parámetros](informe/informe.md#parámetros-de-la-corrida) |
| Media, varianza y desviación estándar experimentales y teóricas | CA-06 y CA-07. [Tabla ampliada](informe/evidencias/resultados.csv) |
| Un gráfico por distribución con histograma, densidad o masa y ambas medias | CA-08. [Nueve gráficos](informe/informe.md#gráficos-de-las-nueve-distribuciones) |
| Tabla de la guía con media y varianza para las nueve distribuciones | CA-09. [Tabla de la guía](informe/evidencias/tabla-guia.csv) |
| Tasas de aceptación, conteos y comparación con $1/M$ y con el 50 % | CA-10, CA-11 y CA-17. [Tasas de aceptación](informe/evidencias/tasas-de-aceptacion.csv) |
| Análisis del efecto del tamaño de muestra | CA-12. [Experimento de convergencia](informe/informe.md#influencia-del-tamaño-de-muestra) |
| Exportación de CSV y PNG | CA-13. [Pruebas de exportación](../tests/services/test_export.py) |
| Interfaz de escritorio con cinco secciones | CA-14. [Pruebas de interfaz](../tests/ui/) · [Pruebas de humo](../tests/test_smoke.py) |
| Fórmulas, aplicaciones en Computación y diez respuestas de control | [Fundamentos matemáticos](matematica/README.md) · [Aplicaciones](informe/informe.md#aplicaciones-en-computación) · [Preguntas de control](informe/informe.md#preguntas-de-control) |
| Informe con procedimiento, resultados, evidencias y conclusiones | [Informe completo](informe/informe.md) · [Demostración técnica archivada](informe/evidencias/demostracion-tecnica.mp4) |

## Pendientes académicos y de plataforma

- Confirmar con el docente la interpretación del método de la corrida, el tratamiento del 50 % y el formato de demostración. Preparar el ensayo y la defensa con la versión de escritorio. [Interpretaciones de la guía](SPEC.md#7-ambigüedades-de-la-guía-y-propuesta) · [Guía de defensa](DEFENSA.md)
- Verificar el arranque y las pruebas en Windows. La matriz de GitHub Actions está configurada para Ubuntu y Windows con Python 3.11, 3.12 y 3.13. [Flujo de CI](../.github/workflows/ci.yml)
