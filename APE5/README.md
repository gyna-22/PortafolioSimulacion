# APE5 - Generador Congruencial Lineal (LCG)

Implementación y comparación de un Generador Congruencial Lineal (Linear Congruential Generator) en **Python (patrón MVC)** y **Java**, junto con visualización gráfica de la secuencia de números pseudoaleatorios.

## Especificaciones

### Algoritmo LCG

El generador sigue la ecuación clásica:

```
X(n) = (a * X(n-1) + c) mod m
U(n) = X(n) / m
```

### Parámetros utilizados

| Parámetro | Valor          | Descripción                          |
|-----------|----------------|--------------------------------------|
| `a`       | `1664525`      | Multiplicador (constantes de Numerical Recipes) |
| `c`       | `1013904223`   | Incremento                           |
| `m`       | `2^32`         | Módulo                               |
| Semilla   | `12345`        | Valor inicial `X(0)`                 |
| `n`       | `10000`        | Cantidad de valores a generar        |

> Con semilla `54321` se demuestra que la secuencia cambia al modificar el estado inicial.

### Características

- **Python (MVC)**:
  - `model.py`: lógica pura del LCG (`LCGModel`), reinicio y generación de secuencias.
  - `view.py`: presentación de tablas y generación de gráficos con `matplotlib`.
  - `controller.py`: coordinación entre modelo y vista (`LCGController`).
  - `main.py`: punto de entrada.
- **Java**: implementación autónoma (`LCGGenerator`) que imprime los 20 primeros valores `X(n)` y `U(n)`.
- **Resultados**: tabla comparativa Python/Java y gráfico de los primeros 500 valores normalizados.

### Estructura del proyecto

```
APE5/
├── informe_respuestas.txt        # Tabla comparativa de las primeras observaciones
├── java/
│   ├── LCGGenerator.java         # Implementación en Java
│   └── LCGGenerator.class        # Clase compilada
├── python_mvc/
│   ├── main.py                   # Punto de entrada
│   ├── model.py                  # Modelo (LCG)
│   ├── view.py                   # Vista (tablas y gráficos)
│   ├── controller.py             # Controlador
│   ├── resultados/
│   │   └── secuencia_lcg.png     # Gráfico generado
│   └── env/                      # Entorno virtual de Python
└── resultados/
    └── secuencia_lcg.png         # Gráfico de referencia
```

## Requisitos

- **Python 3.8+** con `matplotlib` (el proyecto incluye un entorno virtual en `python_mvc/env`).
- **Java JDK 8+**.

Instalación de dependencias (opcional, si no se usa el entorno incluido):

```bash
pip install matplotlib
```

## Uso

### Python

Desde la carpeta `python_mvc`, ejecutar:

```bash
python main.py
```

Con el entorno virtual incluido:

```bash
./env/bin/python main.py
```

Salida esperada:

- Tabla con la comparación de los primeros 20 valores Python vs Java.
- Mensaje indicando la ruta del gráfico generado (`resultados/secuencia_lcg.png`).
- Primer valor `U(1)` usando la semilla `54321`.

### Java

Desde la carpeta `java`:

```bash
javac LCGGenerator.java
java LCGGenerator
```

Salida esperada: los 20 primeros valores `X(n)` y `U(n)` del generador.

### Resultados

Al ejecutar ambas implementaciones con los mismos parámetros se obtiene exactamente la misma secuencia, verificando la correcta implementación del algoritmo. Los resultados se documentan en `informe_respuestas.txt` y la gráfica en `resultados/secuencia_lcg.png`.
