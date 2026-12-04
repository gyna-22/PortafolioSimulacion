# Simulador de Distribuciones de Probabilidad

## Descripción

Aplicación de escritorio para generar muestras aleatorias, comparar sus estadísticas con la teoría y estudiar cómo influye el tamaño de muestra en la precisión. Se desarrolló para la Práctica 10 de la asignatura Simulación de la carrera de Computación de la Universidad Nacional de Loja. [Guía académica](docs/guia-practica.pdf)

## Características principales

- Nueve distribuciones con parámetros, tamaño de muestra y semilla configurables.
- Generación directa y muestreo por aceptación-rechazo con reporte de propuestas y tasas de aceptación.
- Comparación de media, varianza y desviación estándar teóricas y experimentales, con histogramas y curvas de densidad o masa.
- Análisis de convergencia mediante varias réplicas por tamaño de muestra.
- Exportación de resultados en CSV y de gráficos en PNG.

## Distribuciones implementadas

| Distribución | Parámetros | Descripción |
|---|---|---|
| Uniforme | $a$ (mínimo), $b$ (máximo) | Densidad constante en un intervalo. |
| Beta | $\alpha$, $\beta$ (formas) | Proporciones continuas entre 0 y 1. |
| Erlang | $k$ (número de etapas), $\lambda$ (tasa) | Tiempo de espera acumulado en etapas exponenciales de igual tasa. |
| Triangular | $a$ (mínimo), $c$ (moda), $b$ (máximo) | Valores acotados con una estimación más probable. |
| Exponencial | $\lambda$ (tasa) | Tiempo entre eventos de un proceso de Poisson. |
| Gamma | $k$ (forma), $\theta$ (escala) | Duraciones positivas con forma configurable. |
| Poisson | $\lambda$ (media de eventos por intervalo) | Conteo discreto de eventos en un intervalo. |
| Johnson SU | $\gamma$, $\delta$ (formas), $\xi$ (ubicación), $\lambda$ (escala) | Modelo continuo que ajusta la asimetría y las colas. |
| Normal | $\mu$ (media), $\sigma$ (desviación estándar) | Modelo continuo y simétrico con forma de campana. |

Consulta las fórmulas, los soportes y las envolventes de muestreo. [Documentación matemática](docs/matematica/README.md)

## Tecnologías utilizadas

- **Python** y **PySide6** (Qt Widgets) para la aplicación de escritorio.
- **NumPy** y **SciPy** para el muestreo y el cálculo estadístico.
- **Matplotlib** para los gráficos y **Pandas** para las tablas y los archivos CSV.
- **Pytest** y **QtTest** para las pruebas automatizadas, **Ruff** para análisis y formato, y **GitHub Actions** para ejecutarlas en CI.

## Arquitectura

```text
.
├── app.py             Punto de entrada
├── simulador/
│   ├── core/          Contratos, parámetros, registro y semillas
│   ├── distributions/ Modelos de las nueve distribuciones
│   ├── sampling/      Motor de aceptación-rechazo
│   ├── stats/         Estadísticas y errores de estimación
│   ├── plots/         Gráficos de distribución y convergencia
│   ├── services/      Simulación, comparación, convergencia y exportación
│   └── ui/            Ventana, componentes y páginas de PySide6
├── tests/             Pruebas de dominio, servicios, interfaz e integración
└── docs/              Guía académica, fundamentos, informe y evidencias
```

La interfaz obtiene los modelos del registro y delega las corridas en los servicios. La estadística, los gráficos y la exportación usan las muestras de la misma corrida. [Diseño técnico](docs/PLAN.md)

## Requisitos previos

- **Python 3.11, 3.12 o 3.13**, con `venv` y `pip`. El paquete declara Python 3.11 como mínimo y la matriz de pruebas cubre esas tres versiones.
- **Git** y acceso al repositorio por SSH para clonarlo.
- Una sesión gráfica para abrir la ventana.

## Instalación

Clona el repositorio y entra en su directorio.

```text
git clone git@github.com:jxvasquez/practica10-ejemplo.git
cd practica10-ejemplo
```

Crea el entorno virtual e instala la aplicación junto con las herramientas de pruebas. Los ejemplos usan Python 3.13. Si tienes otra de las versiones indicadas, sustituye el número de versión.

**Linux (Bash o Fish)**

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

**Windows (PowerShell)**

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## Ejecución

Desde la raíz del repositorio, activa el entorno para tu terminal y ejecuta la aplicación.

**Linux (Bash)**

```bash
source .venv/bin/activate
python app.py
```

**Linux (Fish)**

```fish
source .venv/bin/activate.fish
python app.py
```

**Windows (PowerShell)**

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

La verificación en Windows está pendiente.

## Uso de la aplicación

1. **Simulación individual.** Configura una distribución, elige el método y consulta sus estadísticas y gráfico. Guarda el CSV o PNG de la corrida.
2. **Comparación general.** Ejecuta las nueve distribuciones con el mismo tamaño, semilla y método. Consulta la tabla de la guía, la tabla ampliada y los gráficos.
3. **Análisis de convergencia.** Ejecuta varias réplicas para distintos tamaños y examina la evolución de los errores de la media y la varianza.
4. **Aplicaciones prácticas.** Consulta las fórmulas, el significado de los parámetros y ejemplos en sistemas informáticos.
5. **Aceptación-rechazo.** Examina las envolventes, los conteos y las tasas experimental y teórica.

## Pruebas automatizadas

Ejecuta estos comandos desde la raíz del repositorio con el entorno virtual activado.

```text
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python -m pip check
```

Las pruebas de interfaz usan Qt en modo `offscreen`. [Configuración de GitHub Actions](.github/workflows/ci.yml)

## Resultados académicos

En **Comparación general**, selecciona **Aceptación-rechazo**, **10 000 muestras** y **semilla 42**, y pulsa **Ejecutar las nueve**. La corrida usa los parámetros predeterminados de cada modelo y calcula la varianza muestral con `ddof=1`. Para la reproducción exacta, el manifiesto registra el entorno, las versiones y las huellas SHA-256 de las muestras. [Informe académico](docs/informe/informe.md) · [Manifiesto de la corrida](docs/informe/evidencias/corrida.json)

- Las medias y varianzas experimentales de las nueve distribuciones quedaron dentro de las tolerancias de la práctica. [Tabla de resultados](docs/informe/evidencias/tabla-guia.csv) · [Verificación técnica](docs/informe/verificacion.md)
- Triangular y Exponencial obtuvieron tasas de aceptación de 49,31 % y 50,11 %, respectivamente. Con sus envolventes, ambas tienen una tasa teórica de 50 %. El informe compara cada tasa experimental con su $1/M$ y con el 50 % solicitado en la guía. [Tasas de aceptación](docs/informe/evidencias/tasas-de-aceptacion.csv)
- En el análisis de la Normal, con 20 réplicas por tamaño, el error absoluto medio de la estimación de la media bajó de 0,856540 a 0,022061 entre 100 y 100 000 muestras. [Resultados de convergencia](docs/informe/informe.md#influencia-del-tamaño-de-muestra)

## Autores
 - Jostin Vasquez
 - Gyna Yupanqui
 - Ismael Gonzalez
 - Miguel Veintimilla
 - Richard Cajas