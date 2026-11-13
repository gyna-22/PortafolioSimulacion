# APE7 - Simulación de Monte Carlo (MVC en Python y Java)

Estimación del valor de **Pi** mediante el método de Monte Carlo, implementada
dos veces con el patrón de arquitectura **MVC (Modelo - Vista - Controlador)**:
una versión en **Python** y otra en **Java**.

## Descripción del método

Se generan `N` puntos aleatorios `(x, y)` dentro del cuadrado unitario
`[0,1] x [0,1]`. Si `x² + y² <= 1`, el punto cae dentro del cuarto de círculo
de radio 1, cuya área es `π/4`. Por lo tanto:

```
π ≈ 4 * (puntos dentro del círculo) / N
```

Ambas versiones usan el **mismo generador congruencial lineal (Park-Miller)**:

```
A = 16807
M = 2147483647
semilla = 12345

estado = (A * estado) % M
aleatorio = estado / M
```

Esto garantiza que Python y Java produzcan **exactamente la misma secuencia
de números y los mismos resultados** para cada tamaño de muestra.

## Especificaciones del código

| Tamaño de muestra (N) | Se usa en la simulación |
|-----------------------|-------------------------|
| 1 000                 | Sí                      |
| 10 000                | Sí (también se guardan los puntos para el gráfico) |
| 100 000               | Sí                      |
| 1 000 000             | Sí                      |

Para cada `N` se calcula y reporta:

- `N`: tamaño de la muestra.
- `pi_est`: estimación de Pi (`4 * nc / N`).
- `error`: error absoluto respecto a Pi real (`|π - pi_est|`).
- `time_ms`: tiempo de ejecución en milisegundos.

### Estructura del proyecto

```
APE7/
├── Python/
│   ├── main.py          # Punto de entrada
│   ├── model.py         # MonteCarloModel: lógica y simulación
│   ├── view.py          # MonteCarloView: tabla de resultados y gráficas
│   ├── controller.py    # MonteCarloController: orquesta modelo y vista
│   └── resultados/      # Salida: graficas_analisis_python.png
└── Java/
    ├── Main.java                    # Punto de entrada
    ├── MonteCarloModel.java         # Lógica y simulación
    ├── MonteCarloView.java          # Tabla (consola) + gráficas (Swing)
    ├── MonteCarloController.java    # Orquestación
    └── resultados/                  # Salida: grafica_montecarlo_java.png,
                                     #         grafica_errores_java.png
```

### Componentes MVC (idénticos en ambos lenguajes)

- **Modelo (`MonteCarloModel`)**: contiene el generador Park-Miller y
  `runSimulation(sizes)`, que devuelve una lista de resultados con `pi_est`,
  `error` y `time_ms`. En `N = 10000` también conserva las coordenadas de los
  puntos dentro/fuera del círculo para la visualización.
- **Vista (`MonteCarloView`)**:
  - Python: imprime la tabla en consola y genera con `matplotlib` dos paneles
    (dispersión de puntos y evolución del error), guardando el PNG y mostrando
    la ventana.
  - Java: imprime la tabla en consola y dibuja los mismos dos paneles con
    `Swing`/`Java2D`, guardándolos como PNG y abriendo una ventana `JFrame`
    (si el entorno no tiene interfaz gráfica, solo guarda las imágenes).
- **Controlador (`MonteCarloController`)**: define los tamaños de muestra y
  ejecuta el modelo, entregando los resultados a la vista.

## Requisitos

- **Python** 3.8+ con `matplotlib` y `numpy`.
- **Java** JDK 11+ (`var` en el controlador requiere Java 10+).

## Cómo ejecutar

### Python

```bash
cd Python

# (Opcional) crear y activar entorno virtual
python3 -m venv .venv
source .venv/bin/activate

pip install matplotlib numpy

python main.py
```

Salida:
- Tabla de resultados en la consola.
- Gráfica guardada en `Python/resultados/graficas_analisis_python.png`
  y mostrada en una ventana.

### Java

```bash
cd Java

javac *.java
java Main
```

Salida:
- Tabla de resultados en la consola.
- Imágenes guardadas en `Java/resultados/`:
  - `grafica_montecarlo_java.png`
  - `grafica_errores_java.png`
- Ventana con ambas gráficas (si hay entorno gráfico disponible).

## Notas

- La semilla se reinicia al inicio de cada corrida (`state = seed`), de modo
  que los resultados son reproducibles.
- La carpeta `resultados/` se crea automáticamente si no existe.
