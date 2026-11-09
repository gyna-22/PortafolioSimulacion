# APE6 - Simulación LCG y Pruebas Estadísticas

Proyecto que implementa un **Generador Congruencial Lineal (LCG)** para generar números
pseudoaleatorios y les aplica pruebas estadísticas (**Chi-cuadrado** y **Kolmogorov-Smirnov**)
para decidir si la secuencia sigue una distribución uniforme. La misma lógica está
implementada en dos versiones independientes: **Python** y **Java**.

## Estructura del proyecto

```
APE6/
├── Python/
│   ├── main.py              # Punto de entrada (Python)
│   ├── src/
│   │   ├── model.py         # LCG + pruebas estadísticas
│   │   ├── view.py          # Impresión de la tabla de resultados
│   │   └── controller.py    # Orquesta modelo y vista
│   └── env/                 # Entorno virtual (dependencias)
└── Java/
    └── src/
        └── ape6/
            ├── Main.java        # Punto de entrada (Java)
            ├── Model.java       # LCG + pruebas estadísticas
            ├── View.java        # Impresión de la tabla de resultados
            └── Controller.java  # Orquesta modelo y vista
```

## Parámetros de la simulación

Ambas versiones usan los mismos valores (definidos en `main`):

| Parámetro | Valor          |
|-----------|----------------|
| SEED      | `12345`        |
| A         | `1664525`      |
| C         | `1013904223`   |
| M         | `2^32`         |
| N         | `1000, 10000, 100000, 1000000` |
| alpha     | `0.05`         |

---

## Versión Python

### Requisitos

- **Python 3.14** (probado con `3.14.4`)
- Dependencia: **SciPy** (instala también NumPy)

### Ejecución

1. Activar el entorno virtual incluido en el proyecto (desde la raíz `APE6/`):

   ```bash
   source env/bin/activate
   ```

   > Si el entorno no existe o está dañado, créalo e instala la dependencia:
   >
   > ```bash
   > python3 -m venv env
   > source env/bin/activate
   > pip install scipy
   > ```

2. Ubicarse en el directorio `Python/` (obligatorio, porque los imports usan `src.*`):

   ```bash
   cd Python
   ```

3. Ejecutar:

   ```bash
   python main.py
   ```

### Salida esperada

```
Ejecutando simulación LCG en Python...

=====================================================================================
            TABLA DE RESULTADOS DE SIMULACIÓN (PYTHON)
=====================================================================================
N          | Pi           | Error        | Tiempo Python   | Decisión H0
-------------------------------------------------------------------------------------
1000       | ...          | ...          | ... s           | ...
...
=====================================================================================
```

---

## Versión Java

### Requisitos

- **JDK 17 o superior** (probado con OpenJDK `25.0.5`)
- No requiere dependencias externas.

### Ejecución

1. Ubicarse en el directorio `Java/src`:

   ```bash
   cd Java/src
   ```

2. Compilar todas las clases del paquete `ape6`:

   ```bash
   javac ape6/*.java
   ```

3. Ejecutar (usando el nombre completo de la clase con el paquete):

   ```bash
   java ape6.Main
   ```

### Salida esperada

```
Ejecutando simulación LCG...

=====================================================================================
            TABLA DE RESULTADOS DE SIMULACIÓN (JAVA)
=====================================================================================
N          | Pi           | Error        | Tiempo Java     | Decisión H0
-------------------------------------------------------------------------------------
1000       | ...          | ...          | ... s           | ...
...
=====================================================================================
```

---

## Descripción de la salida

Para cada valor de `N` la tabla muestra:

- **N**: cantidad de números pseudoaleatorios generados.
- **Pi**: estadístico de la prueba Chi-cuadrado (`χ²`) con 10 intervalos.
- **Error**: diferencia absoluta entre `Pi` y los grados de libertad esperados (`9`).
- **Tiempo**: tiempo de generación de la secuencia (segundos).
- **Decisión H0**: si el p-value es `>= alpha` → `No rechaza H0`; en caso contrario → `Rechaza H0`.

### Métodos estadísticos

- **Chi-cuadrado**: agrupa los números en `k = 10` intervalos y compara las frecuencias
  observadas contra las esperadas. En Python se usa `scipy.stats.chi2`; en Java se calcula
  el p-value con la función Gamma incompleta.
- **Kolmogorov-Smirnov**: compara la distribución empírica con la uniforme. En Python se usa
  `scipy.stats.kstest`; en Java se calcula el estadístico `D` y el p-value con la serie
  asintótica de Kolmogorov.

---

## Comparación rápida de ejecución

| Aspecto              | Python                                   | Java                                  |
|----------------------|------------------------------------------|---------------------------------------|
| Directorio de trabajo| `APE6/Python`                            | `APE6/Java/src`                       |
| Entorno              | `source ../env/bin/activate`             | JDK instalado                         |
| Dependencias         | SciPy / NumPy                            | Ninguna                               |
| Compilar             | No aplica                                | `javac ape6/*.java`                   |
| Ejecutar             | `python main.py`                         | `java ape6.Main`                      |
