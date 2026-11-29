package modelo;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Módulo Modelo (Java): Lógica matemática y estadística de la simulación.
 *
 * Comparte exactamente la misma estructura, métodos y generador pseudoaleatorio
 * con el Modelo en Python (simulacion_modelo.py) bajo la arquitectura MVC.
 */
public class SimulacionModelo {

    // Estructuras de transferencia de datos (equivalentes a los diccionarios en Python)
    public static class ResultadoUniformes {
        public final int n;
        public final double[] muestra;
        public final double mediaExperimental;
        public final double varianzaExperimental;
        public final double mediaTeorica;
        public final double varianzaTeorica;

        public ResultadoUniformes(int n, double[] muestra, double mediaExperimental,
                                  double varianzaExperimental, double mediaTeorica, double varianzaTeorica) {
            this.n = n;
            this.muestra = muestra;
            this.mediaExperimental = mediaExperimental;
            this.varianzaExperimental = varianzaExperimental;
            this.mediaTeorica = mediaTeorica;
            this.varianzaTeorica = varianzaTeorica;
        }
    }

    public static class ResultadoTransformada {
        public final double lambda;
        public final double[] muestra;
        public final double[] primeros10;
        public final int cantidad;

        public ResultadoTransformada(double lambda, double[] muestra, double[] primeros10, int cantidad) {
            this.lambda = lambda;
            this.muestra = muestra;
            this.primeros10 = primeros10;
            this.cantidad = cantidad;
        }
    }

    public static class DatosComparacionDistribucion {
        public final double lambda;
        public final double[] muestra;
        public final double[] xTeorico;
        public final double[] yTeorico;

        public DatosComparacionDistribucion(double lambda, double[] muestra, double[] xTeorico, double[] yTeorico) {
            this.lambda = lambda;
            this.muestra = muestra;
            this.xTeorico = xTeorico;
            this.yTeorico = yTeorico;
        }
    }

    public static class ResultadoEstadisticas {
        public final double lambda;
        public final double mediaTeorica;
        public final double mediaExperimental;
        public final double errorMediaPct;
        public final double varianzaTeorica;
        public final double varianzaExperimental;
        public final double errorVarianzaPct;

        public ResultadoEstadisticas(double lambda, double mediaTeorica, double mediaExperimental,
                                     double errorMediaPct, double varianzaTeorica,
                                     double varianzaExperimental, double errorVarianzaPct) {
            this.lambda = lambda;
            this.mediaTeorica = mediaTeorica;
            this.mediaExperimental = mediaExperimental;
            this.errorMediaPct = errorMediaPct;
            this.varianzaTeorica = varianzaTeorica;
            this.varianzaExperimental = varianzaExperimental;
            this.errorVarianzaPct = errorVarianzaPct;
        }
    }

    public static class FilaTablaLambda {
        public final double lambda;
        public final double mediaTeorica;
        public final double mediaExperimental;
        public final double varianzaTeorica;
        public final double varianzaExperimental;

        public FilaTablaLambda(double lambda, double mediaTeorica, double mediaExperimental,
                               double varianzaTeorica, double varianzaExperimental) {
            this.lambda = lambda;
            this.mediaTeorica = mediaTeorica;
            this.mediaExperimental = mediaExperimental;
            this.varianzaTeorica = varianzaTeorica;
            this.varianzaExperimental = varianzaExperimental;
        }
    }

    public static class ResultadoExperimentoLambdas {
        public final double[] tasas;
        public final Map<Double, double[]> muestras;
        public final List<FilaTablaLambda> tabla;

        public ResultadoExperimentoLambdas(double[] tasas, Map<Double, double[]> muestras,
                                           List<FilaTablaLambda> tabla) {
            this.tasas = tasas;
            this.muestras = muestras;
            this.tabla = tabla;
        }
    }

    // Atributos del modelo (idénticos al modelo en Python)
    private final int n;
    private final long semilla;
    private long estado;
    private double[] u;
    private double[] xExp;
    private double lambdaActual;

    public SimulacionModelo() {
        this(10000, 42L);
    }

    public SimulacionModelo(int n, long semilla) {
        if (n <= 0) {
            throw new IllegalArgumentException("El tamaño de muestra N debe ser mayor que cero.");
        }
        this.n = n;
        this.semilla = semilla;
        this.estado = (semilla ^ 0x5DEECE66DL) & ((1L << 48) - 1);
        this.u = null;
        this.xExp = null;
        this.lambdaActual = 0.5;
    }

    private void reiniciarGenerador() {
        this.estado = (this.semilla ^ 0x5DEECE66DL) & ((1L << 48) - 1);
    }

    private double siguienteUniforme() {
        this.estado = (this.estado * 0x5DEECE66DL + 0xBL) & ((1L << 48) - 1);
        long upper = this.estado >>> 22;
        this.estado = (this.estado * 0x5DEECE66DL + 0xBL) & ((1L << 48) - 1);
        long lower = this.estado >>> 21;
        double valor = ((upper << 27) + lower) / (double) (1L << 53);
        return Math.min(valor, 1.0 - 1e-16);
    }

    private static double calcularMedia(double[] datos) {
        double suma = 0.0;
        for (double v : datos) {
            suma += v;
        }
        return suma / datos.length;
    }

    private static double calcularVarianzaMuestral(double[] datos, double media) {
        double sumaCuadrados = 0.0;
        for (double v : datos) {
            double diff = v - media;
            sumaCuadrados += diff * diff;
        }
        return sumaCuadrados / (datos.length - 1);
    }

    public static double calcularPercentil(double[] datos, double percentil) {
        double[] copia = Arrays.copyOf(datos, datos.length);
        Arrays.sort(copia);
        double pos = (percentil / 100.0) * (copia.length - 1);
        int idxInf = (int) Math.floor(pos);
        int idxSup = (int) Math.ceil(pos);
        if (idxInf == idxSup) {
            return copia[idxInf];
        }
        double frac = pos - idxInf;
        return copia[idxInf] + frac * (copia[idxSup] - copia[idxInf]);
    }

    /**
     * Algoritmo 1: Genera N números aleatorios U(0, 1) y calcula media y varianza.
     */
    public ResultadoUniformes generarUniformes() {
        reiniciarGenerador();
        this.u = new double[this.n];
        for (int i = 0; i < this.n; i++) {
            this.u[i] = siguienteUniforme();
        }
        double media = calcularMedia(this.u);
        double varianza = calcularVarianzaMuestral(this.u, media);
        return new ResultadoUniformes(
                this.n,
                this.u,
                media,
                varianza,
                0.5,
                1.0 / 12.0
        );
    }

    /**
     * Algoritmo 2: Aplica X = -ln(1 - U) / lambda.
     */
    public ResultadoTransformada aplicarTransformadaInversa(double lam) {
        if (lam <= 0.0) {
            throw new IllegalArgumentException("El parámetro lambda debe ser mayor que cero.");
        }
        if (this.u == null) {
            generarUniformes();
        }

        this.lambdaActual = lam;
        this.xExp = new double[this.n];
        for (int i = 0; i < this.n; i++) {
            this.xExp[i] = -Math.log(1.0 - this.u[i]) / lam;
        }

        double[] primeros10 = Arrays.copyOf(this.xExp, Math.min(10, this.xExp.length));
        return new ResultadoTransformada(lam, this.xExp, primeros10, this.xExp.length);
    }

    /**
     * Calcula la función de densidad exponencial f(x) = lambda * exp(-lambda * x).
     */
    public double[] calcularDensidadTeorica(double[] xVals, double lam) {
        if (lam <= 0.0) {
            throw new IllegalArgumentException("El parámetro lambda debe ser mayor que cero.");
        }
        double[] yVals = new double[xVals.length];
        for (int i = 0; i < xVals.length; i++) {
            yVals[i] = lam * Math.exp(-lam * xVals[i]);
        }
        return yVals;
    }

    /**
     * Algoritmo 3: Prepara la muestra exponencial y su curva de densidad teórica.
     */
    public DatosComparacionDistribucion obtenerDatosComparacionDistribucion(double lam) {
        if (this.xExp == null || this.lambdaActual != lam) {
            aplicarTransformadaInversa(lam);
        }

        double xMax = calcularPercentil(this.xExp, 99.5);
        int puntos = 500;
        double[] xTeorico = new double[puntos];
        double paso = xMax / (puntos - 1);
        for (int i = 0; i < puntos; i++) {
            xTeorico[i] = i * paso;
        }
        double[] yTeorico = calcularDensidadTeorica(xTeorico, lam);

        return new DatosComparacionDistribucion(lam, this.xExp, xTeorico, yTeorico);
    }

    /**
     * Algoritmo 4: Compara media y varianza experimentales vs. teóricas.
     */
    public ResultadoEstadisticas compararEstadisticas(double[] muestra, double lam) {
        if (lam <= 0.0) {
            throw new IllegalArgumentException("El parámetro lambda debe ser mayor que cero.");
        }
        if (muestra == null) {
            if (this.xExp == null || this.lambdaActual != lam) {
                aplicarTransformadaInversa(lam);
            }
            muestra = this.xExp;
        }

        double mediaExp = calcularMedia(muestra);
        double varianzaExp = calcularVarianzaMuestral(muestra, mediaExp);
        double mediaTeo = 1.0 / lam;
        double varianzaTeo = 1.0 / (lam * lam);

        double errorMedia = Math.abs(mediaExp - mediaTeo) / mediaTeo * 100.0;
        double errorVarianza = Math.abs(varianzaExp - varianzaTeo) / varianzaTeo * 100.0;

        return new ResultadoEstadisticas(
                lam,
                mediaTeo,
                mediaExp,
                errorMedia,
                varianzaTeo,
                varianzaExp,
                errorVarianza
        );
    }

    /**
     * Algoritmo 5: Genera muestras exponenciales y tabla comparativa para varios lambdas.
     */
    public ResultadoExperimentoLambdas experimentarLambdas(double[] tasas) {
        if (tasas == null || tasas.length == 0) {
            tasas = new double[]{0.5, 1.0, 2.0};
        }
        if (this.u == null) {
            generarUniformes();
        }

        Map<Double, double[]> muestras = new LinkedHashMap<>();
        List<FilaTablaLambda> tabla = new ArrayList<>();

        for (double lam : tasas) {
            if (lam <= 0.0) {
                throw new IllegalArgumentException("Lambda inválido (" + lam + "): debe ser mayor que cero.");
            }
            double[] xLam = new double[this.n];
            for (int i = 0; i < this.n; i++) {
                xLam[i] = -Math.log(1.0 - this.u[i]) / lam;
            }
            muestras.put(lam, xLam);

            ResultadoEstadisticas stats = compararEstadisticas(xLam, lam);
            tabla.add(new FilaTablaLambda(
                    lam,
                    redondear(stats.mediaTeorica, 4),
                    redondear(stats.mediaExperimental, 4),
                    redondear(stats.varianzaTeorica, 4),
                    redondear(stats.varianzaExperimental, 4)
            ));
        }

        return new ResultadoExperimentoLambdas(tasas, muestras, tabla);
    }

    private static double redondear(double valor, int decimales) {
        double factor = Math.pow(10.0, decimales);
        return Math.round(valor * factor) / factor;
    }
}
