# APE8 — Práctica 08: Método de la Transformada Inversa (Python y Java con MVC)

Implementación en **Python** y **Java**. Ambas versiones comparten **exactamente el mismo modelo
matemático, el mismo generador pseudoaleatorio y los mismos resultados**, organizados bajo la
arquitectura **Modelo — Vista — Controlador (MVC)**.

El objetivo es generar variables aleatorias **uniformes U(0, 1)** y, a partir de ellas, variables
aleatorias con **distribución exponencial** mediante el **método de la transformada inversa**, para
luego validar los resultados comparándolos con los valores teóricos.

---

## 1. Especificaciones técnicas

### 1.1 Requisitos

| Componente | Versión mínima |
|------------|----------------|
| Python     | 3.10+          |
| NumPy      | 1.24.0         |
| Matplotlib | 3.7.0          |
| Java (JDK) | 11+            |

- **Python** requiere las dependencias de `Python/requirements.txt` (`numpy`, `matplotlib`).
- **Java** usa únicamente la **JDK estándar** (`java.util`, `java.awt`, `javax.swing`, `javax.imageio`),
  **sin librerías externas**.

### 1.2 Parámetros configurables (por línea de comandos)

| Opción        | Descripción                                   | Valor por defecto |
|---------------|-----------------------------------------------|-------------------|
| `--n`         | Tamaño de la muestra `N`                       | `10000`           |
| `--semilla`   | Semilla del generador (reproducibilidad)       | `42`              |
| `--sin-ventana` | Guarda las gráficas sin abrir ventanas emergentes | desactivado    |

### 1.3 Generador pseudoaleatorio (LCG de 48 bits)

Ambas implementaciones usan el **mismo generador congruencial lineal de 48 bits** (idéntico al de
`java.util.Random`), garantizando resultados reproducibles e iguales entre Python y Java:

- Módulo: `2^48`
- Multiplicador: `0x5DEECE66D`
- Incremento: `0xB`
- Estado inicial: `(semilla ^ 0x5DEECE66D) & (2^48 - 1)`
- Número uniforme: se combinan dos salidas de 26/27 bits para obtener un valor en `[0, 1)`
  con 53 bits de precisión, acotado a `1 - 1e-16` para evitar `log(0)`.

### 1.4 Modelo matemático

1. **Uniformes**: `U ~ U(0, 1)` con media teórica `0.5` y varianza teórica `1/12`.
2. **Transformada inversa (exponencial)**:

   ```
   X = -ln(1 - U) / λ
   ```

   con función de densidad `f(x) = λ · e^(-λx)`, media `1/λ` y varianza `1/λ²`.
3. **Validación**: se comparan media y varianza experimentales contra las teóricas y se calcula el
   error porcentual.

### 1.5 Pasos / algoritmos ejecutados

| Paso | Descripción |
|------|-------------|
| 1 | Generar `N` números `U(0, 1)`; calcular media y varianza experimentales. |
| 2 | Aplicar la transformada inversa con `λ = 0.5`; mostrar los primeros 10 valores. |
| 3 | Graficar el histograma exponencial junto con la densidad teórica `f(x)`. |
| 4 | Comparar media/varianza experimentales vs. teóricas (con error porcentual). |
| 5 | Repetir el experimento para `λ = 0.5, 1.0, 2.0` y generar tabla + gráfica comparativa. |

### 1.6 Resultados generados

En la carpeta `resultados/` (de `Python/` o `Java/`) se generan:

- `01_histograma_uniforme.png` — histograma de `U(0,1)` vs. densidad teórica.
- `02_exponencial_vs_teorica.png` — histograma exponencial vs. curva teórica.
- `03_comparacion_lambdas.png` — comparación para distintos valores de `λ`.
- `tabla_comparativa_lambdas.csv` — tabla con media y varianza teóricas/experimentales.

---

## 2. Estructura del proyecto

```text
APE8/
├── README.md                                 # Este documento
├── Python/
│   ├── main.py                               # Punto de entrada (CLI)
│   ├── requirements.txt                      # Dependencias (numpy, matplotlib)
│   ├── modelo/
│   │   ├── __init__.py
│   │   └── simulacion_modelo.py              # Modelo matemático + generador LCG
│   ├── vista/
│   │   ├── __init__.py
│   │   └── simulacion_vista.py               # Consola, CSV y gráficas Matplotlib
│   ├── controlador/
│   │   ├── __init__.py
│   │   └── simulacion_controlador.py         # Controlador MVC
│   └── resultados/                           # Gráficas (.png) y tabla (.csv)
└── Java/
    ├── src/
    │   ├── Main.java                         # Punto de entrada (CLI)
    │   ├── modelo/
    │   │   └── SimulacionModelo.java         # Mismo modelo + generador LCG
    │   ├── vista/
    │   │   └── SimulacionVista.java          # Consola, CSV y gráficas Java2D/Swing
    │   └── controlador/
    │       └── SimulacionControlador.java    # Controlador MVC
    └── resultados/                           # Gráficas (.png) y tabla (.csv)
```

**Responsabilidad de cada capa (MVC):**

- **Modelo** (`modelo/`): generación pseudoaleatoria, transformada inversa y cálculos estadísticos.
  No conoce la consola ni las gráficas.
- **Vista** (`vista/`): presentación en consola, escritura del CSV y generación de gráficas
  (Matplotlib en Python, Java2D/Swing en Java).
- **Controlador** (`controlador/`): orquesta el orden de los 5 pasos entre el modelo y la vista.
- **`main`**: lee los argumentos de la CLI y arma modelo, vista y controlador.

---

## 3. Cómo ejecutar

### 3.1 Python

```bash
cd APE8/Python
python -m venv .venv
source .venv/bin/activate        # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Con parámetros personalizados y sin abrir ventanas:

```bash
python main.py --n 50000 --semilla 123 --sin-ventana
```

### 3.2 Java (JDK estándar, sin dependencias externas)

Desde terminal:

```bash
cd APE8/Java/src
javac Main.java modelo/*.java vista/*.java controlador/*.java
java Main
```

Con parámetros personalizados y sin abrir ventanas:

```bash
java Main --n 50000 --semilla 123 --sin-ventana
```

> También se puede abrir `APE8/Java/src` directamente en IntelliJ IDEA, NetBeans, Eclipse o VS Code
> y ejecutar la clase `Main`.

Al ejecutarse desde `Java/src`, los resultados se guardan automáticamente en `Java/resultados/`.

---

## 4. Notas

- Los resultados de Python y Java son equivalentes gracias al generador LCG compartido.
- Si se omite `--sin-ventana`, las gráficas se muestran en ventanas emergentes además de guardarse.
- El programa ejecuta la práctica completa (pasos 1 a 5) de forma automática, sin menú interactivo.
