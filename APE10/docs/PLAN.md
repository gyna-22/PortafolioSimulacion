# Arquitectura y diseño técnico

[Especificación](SPEC.md) · [Verificación de la entrega](TASKS.md)

## 1. Stack tecnológico

| Herramienta | Uso | Versión mínima |
|---|---|---|
| Python | Lenguaje único (lógica e interfaz) | 3.11 |
| NumPy | Generación (`numpy.random.Generator`, PCG64) y estadística experimental | 1.26 |
| SciPy | Distribuciones teóricas (`scipy.stats`), momentos, PDF/PMF | 1.11 |
| Matplotlib | Lienzos `QtAgg`, figuras y exportación PNG con `Agg` | 3.8 |
| Pandas | Tablas y CSV | 2.1 |
| PySide6-Essentials | Ventana Qt Widgets, navegación, diálogos nativos y QtTest | 6.8 |
| Pytest | Ejecuta las pruebas, incluidas las de UI con QtTest | 8 |
| Ruff | Lint + formato (línea 100; reglas E, F, I, B, UP) | 0.5 |
| GitHub Actions | Ruff, Pytest con Qt en modo `offscreen` y `pip check` en Ubuntu y Windows con Python 3.11, 3.12 y 3.13 | — |

Sin BD, microservicios, frontend independiente ni servicios externos. `pyproject.toml` declara las versiones mínimas de ejecución y el extra `dev`. `requirements.txt` replica las dependencias de ejecución. El entorno local vive en `.venv/`.

## 2. Arquitectura

Capas con dependencias en un solo sentido: `ui → services → (sampling, stats, plots) → core ← distributions`. Los módulos de `distributions/` solo dependen de `core/`; la UI nunca importa una distribución concreta: la obtiene del registro.

```mermaid
flowchart TD
  subgraph UI[simulador/ui/pages]
    P1[individual]:::p
    P2[comparison]:::p
    P3[convergence]:::p
    P4[applications]:::p
    P5[acceptance_rejection]:::p
  end
  subgraph SVC[simulador/services]
    S1[simulation]
    S2[comparison]
    S3[convergence]
    S4[export]
    S5[interpretation]
  end
  AR[sampling/acceptance_rejection]
  ST[stats/engine]
  PL[plots: style, distribution_plot, grid, convergence_plot]
  subgraph CORE[simulador/core]
    C1[contracts]
    C2[params]
    C3[seeds]
    C4[registry]
  end
  D[(distributions/*.py\n9 módulos)]
  P1 --> S1 & S4 & S5 & PL
  P2 --> S2 & S4 & PL
  P3 --> S3 & PL
  P4 --> C4
  P5 --> S1 & S2
  S1 --> ST & AR & C3 & C4
  S2 --> S1
  S3 --> ST & AR & C3
  S4 --> PL & C4
  S5 --> ST
  AR --> C1
  ST --> C1
  PL --> C1
  C4 -- autodescubre --> D
  D --> C1 & C2
  classDef p fill:#e8f0f7,stroke:#1F5F8B;
```

## 3. Estructura de directorios

```text
.
├── app.py
├── pyproject.toml
├── requirements.txt
├── .github/workflows/ci.yml
├── simulador/
│   ├── core/
│   ├── distributions/
│   ├── sampling/
│   ├── stats/
│   ├── plots/
│   ├── services/
│   └── ui/
│       └── pages/
├── tests/
└── docs/
    ├── matematica/
    └── informe/
        └── evidencias/
```

`core` define los contratos, la validación común, las semillas y el descubrimiento de distribuciones. `ui` reúne la ventana, los componentes, el hilo de trabajo y las cinco páginas. `tests` contiene pruebas unitarias, de conformidad, de interfaz y de integración académica.

## 4. Contratos e interfaces

Resumen de las firmas y tipos de [los contratos compartidos](../simulador/core/contracts.py).

```python
CANONICAL_IDS = ("uniform","beta","erlang","triangular","exponential",
                 "gamma","poisson","johnson","normal")   # orden de la guía
SamplingMethod = Literal["direct", "acceptance_rejection"]
class ParamValidationError(ValueError): ...

@dataclass(frozen=True) class ParamSpec:       # parámetro configurable
    key; label_es; kind ("float"|"int"); default; min; max
    min_exclusive: bool; max_exclusive: bool; step; help_es

@dataclass(frozen=True) class Application:     # ejemplo en Computación
    title_es; description_es

@dataclass(frozen=True) class DistributionInfo:
    description_es; pdf_latex; mean_latex; var_latex; support_es
    param_meaning_es: dict[str,str]; scipy_mapping: str
    defaults_justification_es: str; applications: tuple[Application,...]

@dataclass(frozen=True) class TheoreticalStats: mean; variance; std
@dataclass(frozen=True) class ExperimentalStats:
    n; mean; variance: float | None; std: float | None; ddof
@dataclass(frozen=True) class Envelope:        # envolvente de aceptación-rechazo
    name_es; propose(rng, size)->ndarray
    proposal_pdf(x)->ndarray; proposal_logpdf(x)->ndarray
    M: float; description_es
@dataclass(frozen=True) class ARResult:
    n_target; n_proposed; n_accepted; n_rejected
    rate_experimental; rate_theoretical   # = 1/M
    M; envelope_name; samples
@dataclass(frozen=True) class SimulationResult:
    dist_id; params; n; seed; method: SamplingMethod
    samples; theoretical; experimental; ar: ARResult | None

@runtime_checkable
class Distribution(Protocol):
    id: str; name_es: str; kind: Literal["continuous","discrete"]
    param_specs: tuple[ParamSpec,...]; info: DistributionInfo
    def defaults() -> dict
    def validate(params) -> None                    # lanza ParamValidationError (es)
    def sample(params, n, rng: Generator) -> ndarray # exactamente n valores
    def theoretical_stats(params) -> TheoreticalStats
    def pdf(x, params) -> ndarray                    # PDF (continua) o PMF (discreta)
    def logpdf(x, params) -> ndarray                 # log-PDF o log-PMF, −∞ donde f=0
    def support(params) -> tuple[float,float]        # (lo, hi), ±inf si no acotado
    def acceptance_envelope(params) -> Envelope | None   # None si no aplica
```

Cada distribución implementa el `Protocol` y construye su objeto congelado de SciPy. `validate` usa `core/params.validate_params(param_specs, params)` y sus reglas cruzadas. `acceptance_envelope` devuelve `None` fuera del dominio de su propuesta (Beta con α≤1 o β≤1, Gamma con k<1) o si `M > 100`. Los métodos de densidad de las distribuciones discretas devuelven masa y log-masa, incluida la propuesta geométrica. En generación directa `ar=None`. En aceptación-rechazo `ar` está presente y `result.samples` es el mismo arreglo que `result.ar.samples`.

**Registro (`core/registry.py`).** `get_all(*, require_complete=False) -> dict[str, Distribution]` devuelve los módulos presentes en orden de `CANONICAL_IDS`; `get(dist_id) -> Distribution` consulta un id. Recorre `simulador.distributions` con `pkgutil.iter_modules` e importa cada módulo. Omite los provisionales sin `DISTRIBUTION` y señala errores de importación, objetos que incumplen el protocolo, ids duplicados o ids desconocidos. Con `require_complete=True`, informa los ids faltantes. El doble puede usar un identificador canónico y se inyecta en las pruebas por separado del registro real.

**Servicios (firmas).**
- `stats.engine.summarize(samples, ddof=1) -> ExperimentalStats`; `compare(experimental, theoretical) -> ErrorSummary` (errores absolutos/relativos y z = (x̄−μ)/(σ/√n)).
- `sampling.acceptance_rejection.run(envelope, target_logpdf, n, rng) -> ARResult`. El callable recibe las propuestas y devuelve el logaritmo de la densidad o masa objetivo con los parámetros ya aplicados.
- `services.simulation.run_simulation(dist, params, n, seed, *, method="direct") -> SimulationResult`. Selecciona un solo método y resume sus muestras. Una envolvente ausente al solicitar aceptación-rechazo produce `ParamValidationError` con la distribución y el motivo de no disponibilidad.
- `services.comparison.run_all(n, seed, overrides=None, *, method="direct") -> list[SimulationResult]`. Usa el registro completo y valida todas las envolventes si el método es aceptación-rechazo. `guide_table(results)` conserva cinco columnas y `extended_table(results)` añade el método y las tasas.
- `services.convergence.run_convergence(dist, params, sizes, reps, seed, *, method="direct") -> DataFrame`. Usa el método elegido en cada réplica con los flujos de §7. Registra el método con los datos de la curva.
- `services.export.results_to_csv(results) -> bytes`, `figure_to_png_bytes(fig) -> bytes` delega en `fig_to_png_bytes`, y `save_all(results, out_dir)` resuelve los ids mediante el registro.
- `services.interpretation.interpret(result, dist) -> str` (Markdown).
- `plots.distribution_plot.plot_distribution(result, dist) -> Figure`; `plots.grid.plot_grid(results, distributions) -> list[Figure]` recibe un mapa por id; `plots.convergence_plot.plot_convergence(df) -> Figure`; `plots.distribution_plot.fig_to_png_bytes(fig) -> bytes`.

Los llamadores de gráficos e interpretación pasan la distribución del registro o el doble en pruebas. Se usan sus metadatos, PDF/PMF y soporte en conjunto con `result.params` y `result.samples`. La tabla, las figuras y la exportación se construyen desde el resultado de la corrida, sin volver a muestrear.

## 5. Modelos matemáticos

Notación: μ media, σ² varianza, σ = √σ².

### 5.1 Parámetros, restricciones y parametrización SciPy / NumPy

| Distribución (`id`) | Parámetros (UI) | Restricciones | SciPy | NumPy `Generator` |
|---|---|---|---|---|
| Uniforme (`uniform`) | a, b | a < b | `uniform(loc=a, scale=b−a)` | `uniform(a, b)` |
| Beta (`beta`) | α, β | α>0, β>0 (A-R: α>1 y β>1) | `beta(α, β)` | `beta(α, β)` |
| Erlang (`erlang`) | k (entero), λ (tasa) | k∈ℕ, k≥1, λ>0 | `erlang(a=k, scale=1/λ)` | `gamma(shape=k, scale=1/λ)` |
| Triangular (`triangular`) | a (mín), c (moda), b (máx) | a < b, a ≤ c ≤ b | `triang(c=(c−a)/(b−a), loc=a, scale=b−a)` | `triangular(a, c, b)` |
| Exponencial (`exponential`) | λ (tasa) | λ>0 | `expon(scale=1/λ)` | `exponential(1/λ)` |
| Gamma (`gamma`) | k (forma), θ (escala) | k>0, θ>0 (A-R: k≥1) | `gamma(a=k, scale=θ)` | `gamma(k, θ)` |
| Poisson (`poisson`) | λ | λ>0 | `poisson(mu=λ)` | `poisson(λ)` |
| Johnson SU (`johnson`) | γ, δ, ξ, λ | δ>0, λ>0 (γ, ξ reales) | `johnsonsu(a=γ, b=δ, loc=ξ, scale=λ)` | transformación: ξ + λ·sinh((Z−γ)/δ), Z = `standard_normal` |
| Normal (`normal`) | μ, σ | σ>0 | `norm(loc=μ, scale=σ)` | `normal(μ, σ)` |

Rangos numéricos de la aplicación, aplicados en UI y servicios: a, b, c, ξ, μ ∈ [−10⁶, 10⁶]; α, β, k, θ, λ, σ ∈ [10⁻⁶, 100] (Erlang k entero en [1, 50]; Poisson λ ∈ [10⁻⁶, 1000]); γ ∈ [−10, 10]; δ ∈ [0.3, 10]. Uniforme y Triangular requieren b−a ≥ 10⁻⁶. Las restricciones matemáticas de la tabla describen las distribuciones; los límites de la aplicación protegen la representación en `float64`. Se rechazan valores no finitos y booleanos como parámetros numéricos. Si algún cálculo requerido produce momentos o muestras no finitos, se informa el error en español.

### 5.2 Fórmulas teóricas

| Distribución | f(x) o p(k) | μ | σ² |
|---|---|---|---|
| Uniforme | 1/(b−a), x∈[a,b] | (a+b)/2 | (b−a)²/12 |
| Beta | x^(α−1)(1−x)^(β−1)/B(α,β), x∈[0,1] | α/(α+β) | αβ/[(α+β)²(α+β+1)] |
| Erlang | λ^k x^(k−1) e^(−λx)/(k−1)!, x≥0 | k/λ | k/λ² |
| Triangular | 2(x−a)/[(b−a)(c−a)] si a≤x<c y c>a; 2(b−x)/[(b−a)(b−c)] si c≤x≤b y c<b; si c=b, aplicar la rama creciente hasta x=b inclusive. La densidad vale 0 fuera de [a,b]. | (a+b+c)/3 | ((a−b)²+(a−c)²+(b−c)²)/36 |
| Exponencial | λ e^(−λx), x≥0 | 1/λ | 1/λ² |
| Gamma | x^(k−1) e^(−x/θ)/(Γ(k)θ^k), x>0 | kθ | kθ² |
| Poisson | e^(−λ) λ^k/k!, k=0,1,… | λ | λ |
| Johnson SU | δ/(λ√(2π(1+z²))) · exp(−½(γ+δ·asinh z)²), z=(x−ξ)/λ | ξ − λ·e^(1/(2δ²))·sinh(γ/δ) | (λ²/2)(e^(1/δ²)−1)(e^(1/δ²)·cosh(2γ/δ)+1) |
| Normal | exp(−(x−μ)²/(2σ²))/(σ√(2π)) | μ | σ² |

Los valores teóricos provienen de SciPy (`dist.stats(moments="mv")`), con fórmulas estables equivalentes cuando sea necesario evitar cancelación numérica. Las pruebas CA-06 usan tolerancia relativa 1e-12 y una tolerancia absoluta acorde a la escala del caso cuando el valor de referencia está cerca de cero.

### 5.3 Parámetros por defecto y justificación [G: documentarlos y justificarlos]

| Distribución | Defecto | μ teórica | σ² teórica | Justificación |
|---|---|---|---|---|
| Uniforme | a=0, b=10 | 5 | 8.3333 | Rango entero simple; μ y σ² verificables a mano. |
| Beta | α=2, β=5 | 0.2857 | 0.02551 | Unimodal y asimétrica a la derecha en [0,1]; modela proporciones (p. ej. tasa de aciertos de caché); cumple α,β>1 (A-R aplicable). |
| Erlang | k=3, λ=0.5 | 6 | 12 | Suma de 3 etapas exponenciales; comparte λ con la Exponencial para ilustrar Erlang(1,λ)=Exp(λ). |
| Triangular | a=0, c=3, b=10 | 4.3333 | 4.3889 | Estimación de tres puntos (mín/moda/máx) con moda desplazada. |
| Exponencial | λ=0.5 | 2 | 4 | Media de 2 unidades de tiempo entre eventos. |
| Gamma | k=2.5, θ=2 | 5 | 10 | k no entero para distinguirla de Erlang; k≥1 (A-R aplicable). |
| Poisson | λ=4 | 4 | 4 | Media baja para ver bien la asimetría de la PMF (4 llegadas por intervalo). |
| Johnson SU | γ=−1, δ=1.5, ξ=0, λ=1 | 0.8956 | 1.1651 | γ<0 produce asimetría positiva moderada; δ=1.5 mantiene curtosis acotada y envolvente eficiente (§6). |
| Normal | μ=50, σ=10 | 50 | 100 | Ejemplo de latencia en ms; escala distinguible de las demás. |

Defaults globales: n = 10 000 [G], semilla = 42 [P].

### 5.4 Relación Erlang – Gamma – Exponencial

Gamma(k, θ) con k∈ℕ es Erlang(k, λ=1/θ); Exponencial(λ) = Erlang(1, λ) = Gamma(1, 1/λ); Erlang(k, λ) es la suma de k exponenciales independientes de tasa λ. Implementación: Erlang se muestrea con `gamma(shape=k, scale=1/λ)`; una prueba verifica estadísticamente que coincide (media y varianza) con la suma de k exponenciales.

### 5.5 Discretas vs. continuas

Poisson usa **PMF** (probabilidad en cada entero; la suma vale 1) y las demás **PDF** (densidad; el área bajo la curva vale 1). En el gráfico: continuas → `hist(density=True)` + curva de la PDF; Poisson → barras de ancho 1 centradas en enteros (frecuencia relativa = `density=True` con ancho 1) + PMF teórica como puntos/stems.

### 5.6 Convención de varianza experimental [P, AMB-04]

`s² = Σ(xᵢ−x̄)²/(n−1)` (`ddof=1`), constante única `DDOF = 1` en `stats/engine.py`; σ experimental = √s². Con una observación se informa la media y se devuelven varianza y desviación experimental ausentes (`None`). Una muestra vacía produce error. Si el valor teórico es cero, su error relativo es ausente. Si la desviación teórica es cero, también falta la puntuación z. UI y CSV representan esos campos sin convertirlos en cero. La media teórica y la varianza teórica son las poblacionales E[X] y E[(X−E[X])²] de [G] §5.1.

## 6. Aceptación-rechazo [P, desarrolla AMB-01/02]

### 6.1 Algoritmo (ACEPTACION_RECHAZO)

Objetivo f (PDF/PMF), propuesta g con muestreo directo y constante M ≥ sup f/g. Repetir hasta tener n aceptadas: `x ~ g`, `u ~ U(0,1)`; si `u·M·g(x) ≤ f(x)` aceptar x, si no rechazar. La probabilidad de aceptar es **1/M** (eficiencia teórica de la envolvente); el número esperado de propuestas es n·M.

Implementación (`sampling/acceptance_rejection.py`): validar n entero positivo y M finito en [1, 100]. Usar lotes de tamaño mín(65 536, ⌈1.2·restantes·M⌉+100) y conservar hasta n aceptadas. Contar propuestas hasta la n-ésima aceptación y descartar el resto del último lote. La tasa experimental es n aceptadas / propuestas contabilizadas. Evaluar la aceptación con `log(u) < log(f) − log(g) − log(M)`, usando las log-densidades o log-masas de las propuestas y objetivos. Rechazar f=0, detectar propuestas incompatibles con g y señalar valores indefinidos o incumplimientos de la cota que excedan el redondeo. La muestra final y los lotes tienen memoria O(n) y O(tamaño máximo del lote), respectivamente.

### 6.2 Envolventes y tasa teórica 1/M

En variables estandarizadas, M es independiente de la ubicación y escala salvo donde se indica.

| Distribución | Propuesta g | M | Justificación de la cota | Tasa teórica (defecto) |
|---|---|---|---|---|
| Uniforme | U(a,b) | 1 | f = g | 100 % |
| Triangular | U(a,b) | 2 | máx f = 2/(b−a) | **50 %** (para todo a,c,b) |
| Beta (α,β>1) | U(0,1) | f(moda), moda=(α−1)/(α+β−2) | f unimodal | 40.69 % |
| Exponencial | Exp(λ/2) | 2 | f/g = 2e^(−λx/2) ≤ 2 | **50 %** (envolvente didáctica) |
| Gamma (k≥1) / Erlang | Exp con media kθ | k^k·e^(1−k)/Γ(k) | Si k>1, f/g ∝ x^(k−1)e^(−x(k−1)/(kθ)), máximo en x=kθ. Si k=1, f=g y M=1. | Gamma(2.5,2): 60.29 %; Erlang(3,0.5): 54.73 % |
| Normal | Laplace(μ, σ) | √(2e/π) | φ(y)/(½e^(−\|y\|)) = √(2/π)·e^(−y²/2+\|y\|), máximo en \|y\|=1 | 76.02 % |
| Poisson | Geométrica(p=1/(λ+1)) en {0,1,…} | e^(−λ)(λ+1)^(k*+1)/k*!, k*=⌊λ⌋+1 | cociente de pmf c_k=e^(−λ)(λ+1)^(k+1)/k! con c_(k+1)/c_k=(λ+1)/(k+1), crece hasta k* y decrece después: máximo exacto, calculado con `lgamma` | 41.93 % |
| Johnson SU | Cauchy(ξ, λ) | **M_SU** (§6.3) | cota demostrada | 34.61 % |

Con `numpy`: Geométrica = `rng.geometric(p)−1` (soporte de NumPy {1,2,…}); Cauchy = `ξ + λ·rng.standard_cauchy()`; Laplace = `rng.laplace(μ, σ)`.

### 6.3 Johnson SU: cota superior demostrada

Sea z = (x−ξ)/λ. El cociente f/g con g = Cauchy estándar 1/(π(1+z²)) es (la ubicación y escala se cancelan)

r(z) = δ·√(π/2)·√(1+z²)·exp(−½(γ+δ·asinh z)²).

Con t = asinh z (biyección ℝ→ℝ), √(1+z²) = cosh t y

r = δ·√(π/2)·cosh t·exp(−½(γ+δt)²), cosh t = (eᵗ+e^(−t))/2.

Para s∈{+1,−1}, h_s(t) = s·t − ½(γ+δt)² es una parábola cóncava; su máximo se alcanza en γ+δt = s/δ y vale h_s* = 1/(2δ²) − s·γ/δ. Luego

r ≤ δ·√(π/2)·½·[e^(1/(2δ²)−γ/δ) + e^(1/(2δ²)+γ/δ)] = **M_SU = δ·√(π/2)·e^(1/(2δ²))·cosh(γ/δ)**

(la suma de dos máximos acota al máximo de la suma). M_SU es una **cota superior válida y de forma cerrada**; no se obtiene por búsqueda numérica. Es conservadora: el supremo real es menor (con los defaults ≈ 2.560 frente a M_SU ≈ 2.889). La tasa teórica informada es 1/M_SU, la eficiencia del algoritmo **tal como está implementado** (34.61 % con los defaults). Verificación: test paramétrico que comprueba r(z) ≤ M_SU en una rejilla densa de z para una malla de (γ, δ) y que el supremo numérico no supera a M_SU; el test es una comprobación, no la fuente de M. Para δ pequeño M_SU crece (≈ e^(1/(2δ²))), por eso `acceptance_envelope` devuelve `None` si M>100.

### 6.4 Referencia del 50 % [G] frente a la tasa real [P]

En aceptación-rechazo se muestran las tasas experimental y teórica (1/M) y las diferencias en puntos porcentuales con 1/M y con la referencia académica del 50 %. Las envolventes de Triangular y Exponencial garantizan 1/M=50 %. Para los valores predeterminados son las dos coincidencias. Otros parámetros también pueden dar 50 %, como Poisson con λ≈2.3452036767. Para generación directa, las métricas de aceptación se muestran como no aplicables.

### 6.5 Corrida académica

Como interpretación conservadora pendiente de confirmación docente, usar `run_all(n=10_000, seed=42, method="acceptance_rejection")` con parámetros predeterminados y las nueve envolventes verificadas. Una envolvente inválida bloquea esa corrida e identifica la distribución. La tabla de la guía conserva sus cinco columnas, con método y condiciones en el texto que la acompaña. Exportar tabla ampliada, nueve figuras y evidencia de esa misma corrida con método, semilla, parámetros, conteos, tasas y versiones de librerías. El informe enlaza el video de demostración.

## 7. Reproducibilidad

`seeds.make_rng(seed, dist_id, stream=0)` = `Generator(PCG64(SeedSequence(entropy=seed, spawn_key=(CANONICAL_IDS.index(dist_id), stream))))`. Los flujos deterministas se separan por distribución y método. Usar 0 para generación directa, 1 para aceptación-rechazo y, en convergencia, `100 + 2000·idx_tamaño + 2·repetición + índice_método` (hasta 999 repeticiones, índice 0 para directa y 1 para aceptación-rechazo). La igualdad exacta se verifica con el mismo método, argumentos, versiones, compilación y entorno. Las pruebas comparan flujos en casos representativos y verifican que una corrida sea independiente del orden de ejecución.

## 8. Diseño de interfaz (Qt Widgets, español)

Tema claro con acento `#1F5F8B` en la ventana Qt. La navegación lateral cambia entre cinco widgets persistentes en un `QStackedWidget` de `window.py`. Arranque con `python app.py`. Paleta de gráficos: histograma `#8FB8D6`, curva teórica `#1F5F8B`, media teórica `#C0392B` discontinua, media experimental `#2E8B57` continua (distinguibles también por estilo de línea).

1. **Simulación individual**. Columna izquierda con distribución, método, parámetros dinámicos desde `ParamSpec`, n, semilla y botón «Simular» en un formulario. Los campos de parámetros conservan su precisión hasta la validación en el dominio. La semilla se lee como entero a partir del texto. A la derecha se muestran método, estadísticas, tasas cuando correspondan, gráfico, interpretación y guardado de PNG y CSV mediante un diálogo nativo. Los errores se muestran en español junto al formulario.
2. **Comparación general**. Selector de método, n y semilla globales, y botón «Ejecutar las nueve». Pestañas «Tabla de la guía», «Tabla ampliada» y «Gráficos». La galería desplazable reúne las nueve figuras y permite guardar sus PNG. El CSV usa la misma corrida.
3. **Análisis de convergencia**. Distribución, método, parámetros, tamaños (por defecto 100, 500, 1 000, 5 000, 10 000, 50 000, 100 000) y repeticiones R (20). Gráfico log-log del error absoluto de la media y error relativo de la varianza vs. n, con referencia asintótica σ·√(2/π)/√n para la media, tabla e interpretación. Los errores nulos o ausentes no se dibujan en escala logarítmica y conservan su valor en la tabla.
4. **Aplicaciones prácticas**. Selector de distribución: descripción, fórmulas renderizadas con MathText, significado de parámetros, defaults y justificación, ejemplos en sistemas informáticos (todo desde `DistributionInfo`).
5. **Aceptación-rechazo**. Explicación del algoritmo y de 1/M, envolvente, conteos, tasas y referencia 50 %. Ejecuta el servicio de simulación en modo aceptación-rechazo y reutiliza el de comparación para la tabla de las nueve, con aviso si falta alguna envolvente.

Los servicios se ejecutan en un hilo de trabajo por ventana. Qt conserva los formularios y los últimos resultados válidos al cambiar de página. Cada figura exportable se serializa antes de adjuntarla a su lienzo QtAgg. Al reemplazar una corrida se liberan sus controles y figuras anteriores. Los histogramas continuos usan `ceil(√n)` bins acotados a [20, 100] y calculados con todas las muestras. Poisson usa siempre barras de ancho uno con frecuencias relativas sobre el total. Para soportes finitos se muestra el intervalo de soporte y se evitan singularidades al evaluar la curva. Para soportes no acotados se puede recortar solo la vista a los cuantiles 0.1 %–99.9 %, indicando el recorte. Si los cuantiles coinciden se amplía el rango visible para incluir la muestra y las medias.

## 9. Flujo de ejecución

```mermaid
sequenceDiagram
  participant U as Usuario
  participant UI as Página Qt
  participant R as registry
  participant S as services.simulation
  participant D as Distribution
  participant E as stats.engine
  participant A as acceptance_rejection
  participant P as plots
  U->>UI: elige distribución, parámetros, n, semilla y método
  UI->>R: get(id)
  UI->>S: run_simulation(dist, params, n, seed, method=...)
  S->>D: validate(params)
  alt generación directa
    S->>D: sample(params, n, make_rng(seed,id,0))
  else aceptación-rechazo
    S->>D: acceptance_envelope(params)
    S->>A: run(envelope, target_logpdf, n, make_rng(seed,id,1))
    A-->>S: ARResult con muestras aceptadas
  end
  S->>E: summarize(samples) + theoretical_stats(params)
  S-->>UI: SimulationResult
  UI->>P: plot_distribution(result, dist)
  UI-->>U: métricas, gráfico, interpretación, descargas
```

## 10. Estrategia de pruebas

Pytest con semilla fija; ninguna prueba depende de azar no controlado. Los tests lentos (> 5 s) se marcan `@pytest.mark.slow`; se ejecutan también en CI.

| Área | Qué verifica | Tolerancia / criterio |
|---|---|---|
| Validación | Casos válidos/ inválidos por distribución (SPEC CA-05) | Excepción con mensaje en español |
| Reproducibilidad | Mismos argumentos ⇒ `array_equal`; separación de semillas y flujos en escenarios representativos. Las muestras no dependen del orden de ejecución. | Exacta en el mismo entorno |
| Cantidad | `len(sample) == n` para n ∈ {1, 100, 10 000} | Exacta |
| Soporte | Muestras dentro de `support(params)`; Poisson enteros ≥ 0 | Exacta |
| Exactitud teórica | `theoretical_stats` vs. fórmulas de §5.2 | rel. 1e-12 y tolerancia absoluta apropiada cerca de cero |
| Aproximación estadística | n=10 000, semilla 42, parámetros por defecto | \|x̄−μ\| ≤ 4σ/√n; \|s²−σ²\| ≤ 4σ²√((κ_exc+2)/n), κ_exc de SciPy. Umbrales de regresión basados en Var(x̄)=σ²/n y Var(s²)≈σ⁴(κ_exc+2)/n. Su cobertura depende de la distribución y n |
| Aceptación-rechazo | Cotas en rejilla densa y casos de cola; M_SU verificado sobre una malla de parámetros; lotes acotados; conteos exactos al descartar el excedente. | CA-10. El umbral de tasa es aproximado bajo la regla de parada por n aceptaciones. Para M=1 se exige tasa 1 |
| Gráficos | Figura con 2 `axvline`, título, ejes, leyenda y cuadrícula; histograma normalizado (área ≈ 1) | Estructural; PNG con firma `\x89PNG` y dimensiones esperadas (no se compara píxel a píxel) |
| Exportación | CSV releíble (UTF-8, columnas en español); PNG válido; `save_all` crea los archivos | Exacta |
| Convergencia | Tendencia global del error medio de x̄ entre n=100 y 100 000 en un caso de referencia con semilla fija. Las fluctuaciones locales son esperables. | Pendiente log-log ∈ [−0.65, −0.35] para el caso de referencia |
| Integración | `run_all` con los dos métodos. La corrida oficial pasa sus mismas muestras a estadísticas, tablas, gráficos y exportación y conserva su procedencia. | CA-09, CA-13, CA-17 |
| UI | Arranque con `python app.py` y navegación por las cinco páginas. Pruebas de interacción con QtTest en modo `offscreen`. | CA-14 |
| Conformidad | Probar `FakeDistribution` y las nueve distribuciones. Exigir el registro completo al ejecutar la comparación. | CA-01 |

## 11. Decisiones técnicas justificadas

| ID | Decisión | Justificación |
|---|---|---|
| D-01 | `Protocol` + dataclasses, sin clase base ni helper compartido | Evita acoplamiento y sobreingeniería; cada módulo construye su objeto SciPy (~5 líneas). |
| D-02 | Autodescubrimiento de distribuciones | Permite descubrir las implementaciones por su contrato y ordenarlas mediante los identificadores canónicos. |
| D-03 | `numpy.random.Generator`/PCG64 con `SeedSequence` y `spawn_key` | Flujos independientes y reproducibles por distribución. |
| D-04 | Teoría vía SciPy, con expresiones equivalentes estables donde haga falta | Cumple [G] Act.2 y verifica la exactitud con fórmulas cerradas. |
| D-05 | Johnson SU con muestreo por transformación | Exacto y eficiente; la envolvente Cauchy se usa solo en A-R. |
| D-06 | M de Johnson en forma cerrada (§6.3) | Garantía matemática de la envolvente; la rejilla solo verifica. |
| D-07 | Generación directa y A-R seleccionables, con A-R en la corrida académica | Interpretación conservadora de AMB-02, pendiente de confirmación docente. |
| D-08 | 50 % como referencia, 1/M como tasa teórica real | Resuelve AMB-01 con rigor matemático. |
| D-09 | `ddof=1` | Estimador insesgado; AMB-04. |
| D-10 | Ventana Qt Widgets con `QStackedWidget` | Una página por módulo, diálogos nativos y lienzos QtAgg. |
| D-11 | Matplotlib con backend `Agg` y figuras cerradas | Funciona sin pantalla (CI y exportación) y evita fugas de memoria. |
| D-13 | Windows y Linux en la matriz de CI | Ejecuta las mismas verificaciones automatizadas en ambos sistemas. |
| D-14 | Código en inglés; UI y docs en español | Estándar de herramientas; requerimiento de idioma de UI [E]. |
