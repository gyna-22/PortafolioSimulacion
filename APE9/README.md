# Práctica Nro. 009 - Método de Aceptación-Rechazo de Von Neumann

Proyecto desarrollado bajo el patrón de arquitectura **Modelo - Vista - Controlador (MVC)** en Python para la asignatura de **Simulación** (Carrera de Computación - Universidad Nacional de Loja).

El programa simula la generación de variables aleatorias mediante el **método de aceptación-rechazo de Von Neumann** para dos distribuciones en el intervalo `[0, 1]`:

- **Distribución principal:** `f(x) = 2x`, con `g(x) = 1` (Uniforme(0,1)) y `M = 2`.
- **Distribución complementaria:** `f(x) = 3x²`, con `g(x) = 1` (Uniforme(0,1)) y `M = 3`.

Para cada distribución se simulan muestras de `N = 1000`, `5000` y `10000` candidatos, se comparan la eficiencia experimental y teórica, y se exportan las gráficas a la carpeta `resultados/`.

## Estructura del Proyecto (MVC)

```text
APE9/
├── main.py                                  # Punto de entrada de la aplicación
├── requirements.txt                         # Dependencias necesarias (numpy, matplotlib)
├── README.md                                # Documentación de la práctica
├── modelo/
│   ├── __init__.py
│   └── aceptacion_rechazo.py                # Lógica matemática del método (f(x)=2x y f(x)=3x^2)
├── vista/
│   ├── __init__.py
│   └── consola_y_graficos.py                # Tablas comparativas, histogramas, curvas y preguntas de control
├── controlador/
│   ├── __init__.py
│   └── simulacion_controller.py             # Coordinación de simulaciones para N = 1000, 5000, 10000
└── resultados/                              # Carpeta donde se exportan las gráficas PNG generadas
```

## Especificaciones del Código

### 1. Modelo (`modelo/aceptacion_rechazo.py`)

Clase `ModeloAceptacionRechazo` que contiene la lógica matemática del método.

| Elemento | Descripción |
| --- | --- |
| `__init__(tipo_distribucion="principal")` | Configura el tipo de distribución (`"principal"` o `"complementaria"`), la constante `M` y la eficiencia teórica (`1/M`). |
| `f(x)` | Función de densidad objetivo `f(x)`. Devuelve `2x` o `3x²` según el tipo. |
| `g(x)` | Función de densidad propuesta `g(x) = 1` (Uniforme(0,1)). |
| `simular(n_candidatos, semilla=None)` | Ejecuta el algoritmo para `N` candidatos y retorna un diccionario con los resultados. |

Proceso de simulación (para cada candidato):

1. Generar `X ~ Uniforme(0, 1)` a partir de `g(x)`.
2. Generar `U ~ Uniforme(0, 1)`.
3. Calcular `f(X)` y `g(X)`.
4. Calcular la razón de aceptación `R = f(X) / (M · g(X))`.
5. Aceptar el valor si `U <= R`; en caso contrario, rechazarlo.

El diccionario retornado contiene: `N`, `aceptados`, `rechazados`, `eficiencia_experimental`, `eficiencia_teorica`, `M`, `tipo`, `datos_aceptados_x`, `datos_aceptados_u`, `datos_rechazados_x` y `datos_rechazados_u`.

### 2. Vista (`vista/consola_y_graficos.py`)

Clase `VistaSimulacion` encargada de la presentación de resultados.

| Método | Descripción |
| --- | --- |
| `__init__(carpeta_salida="resultados")` | Crea la carpeta de salida si no existe. |
| `mostrar_encabezado(titulo)` | Imprime un encabezado decorativo en consola. |
| `mostrar_tabla_resultados(lista_resultados, nombre_distribucion)` | Muestra la tabla comparativa de aceptados, rechazados y eficiencias para cada `N`. |
| `graficar_resultados(lista_resultados, modelo, prefijo_archivo)` | Genera y guarda una figura con histogramas de muestras aceptadas vs. curva teórica, y la dispersión de aceptados/rechazados bajo `M·g(x)`. |
| `mostrar_preguntas_control()` | Imprime las preguntas de control con sus respuestas teóricas. |

### 3. Controlador (`controlador/simulacion_controller.py`)

Clase `ControladorSimulacion` que coordina el flujo completo de la práctica.

- `__init__()`: crea la vista y define los tamaños de muestra `[1000, 5000, 10000]`.
- `ejecutar_practica_completa()`:
  1. Simula la distribución principal `f(x) = 2x` (`M = 2`, eficiencia teórica 50%).
  2. Simula la distribución complementaria `f(x) = 3x²` (`M = 3`, eficiencia teórica 33.33%).
  3. Muestra las tablas, genera las gráficas y presenta las preguntas de control.

### 4. Punto de entrada (`main.py`)

Instancia `ControladorSimulacion` y ejecuta `ejecutar_practica_completa()`.

## Requisitos e Instalación

1. Verifica que tengas **Python 3.8 o superior** instalado:
   ```bash
   python --version
   ```
2. (Opcional pero recomendado) Crea y activa un entorno virtual:
   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Linux / macOS
   .venv\Scripts\activate           # Windows
   ```
3. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

Dependencias (`requirements.txt`):

- `numpy >= 1.24.0`
- `matplotlib >= 3.7.0`

## Cómo Ejecutar

Desde la raíz del proyecto (`APE9/`):

```bash
python main.py
```

Al ejecutarse, el programa:

1. Imprime en consola las tablas comparativas de eficiencia para cada distribución y valor de `N`.
2. Abre ventanas con las gráficas generadas (histogramas y dispersión aceptados/rechazados).
3. Guarda las imágenes PNG en la carpeta `resultados/`:
   - `grafica_distribucion_principal_2x.png`
   - `grafica_distribucion_complementaria_3x2.png`
4. Muestra las preguntas de control con sus respuestas.

> **Nota:** Si ejecutas el programa en un servidor sin entorno gráfico, las ventanas de `matplotlib` no se abrirán, pero las gráficas se guardarán igualmente en `resultados/`.

## Resultados Esperados

| Distribución | M | Eficiencia Teórica | Tamaños de muestra |
| --- | --- | --- | --- |
| Principal `f(x) = 2x` | 2 | 50.00% | 1000, 5000, 10000 |
| Complementaria `f(x) = 3x²` | 3 | 33.33% | 1000, 5000, 10000 |

A medida que `N` aumenta, la eficiencia experimental converge a la eficiencia teórica y el histograma de las muestras aceptadas se ajusta con mayor fidelidad a la curva de densidad `f(x)`.
