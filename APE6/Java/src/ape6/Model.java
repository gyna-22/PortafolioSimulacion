package ape6;

import java.util.Arrays;

public class Model {
    public double[] generateLCG(long seed, long a, long c, long m, int n) {
        double[] numbers = new double[n];
        long x = seed;
        for (int i = 0; i < n; i++) {
            x = (a * x + c) % m;
            if (x < 0) x += m;
            numbers[i] = (double) x / m;
        }
        return numbers;
    }

    public double calculateChiSquare(double[] numbers, int k) {
        int n = numbers.length;
        double expected = (double) n / k;
        int[] observed = new int[k];
        for (double num : numbers) {
            int index = (int) (num * k);
            if (index == k) index--;
            observed[index]++;
        }
        double chi2 = 0;
        for (int o : observed) {
            chi2 += Math.pow(o - expected, 2) / expected;
        }
        return chi2;
    }

    // Cálculo numérico estable del p-value para Chi-cuadrado (gl = 9)
    public double calculateChiSquarePValue(double chi2) {
        double k = 9.0;
        double p = chisqCDF(chi2, (int) k);
        double pValue = 1.0 - p;
        if (Double.isNaN(pValue) || pValue < 0) pValue = 0.0;
        if (pValue > 1.0) pValue = 1.0;
        return pValue;
    }

    public double calculateKS(double[] numbers) {
        int n = numbers.length;
        double[] sorted = numbers.clone();
        Arrays.sort(sorted);
        double maxD = 0;
        for (int i = 0; i < n; i++) {
            double dPlus = ((double) (i + 1) / n) - sorted[i];
            double dMinus = sorted[i] - ((double) i / n);
            maxD = Math.max(maxD, Math.max(dPlus, dMinus));
        }
        return maxD;
    }

    // P-value para Kolmogorov-Smirnov
    public double calculateKSPValue(double d, int n) {
        double lambda = (Math.sqrt(n) + 0.12 + 0.11 / Math.sqrt(n)) * d;
        double sum = 0;
        for (int k = 1; k <= 100; k++) {
            sum += Math.pow(-1, k - 1) * Math.exp(-2 * k * k * lambda * lambda);
        }
        double p = 2 * sum;
        if (Double.isNaN(p) || p < 0) p = 0.0;
        if (p > 1.0) p = 1.0;
        return p;
    }

    // Función auxiliar CDF Chi-cuadrado vía Gamma Incompleta
    private double chisqCDF(double x, int df) {
        if (x <= 0) return 0.0;
        return gammaIncomplete(df / 2.0, x / 2.0);
    }

    private double gammaIncomplete(double a, double x) {
        double sum = 1.0 / a;
        double value = 1.0 / a;
        for (int n = 1; n < 1000; n++) {
            value *= x / (a + n);
            sum += value;
            if (Math.abs(value) < 1e-12) break;
        }
        return Math.pow(x, a) * Math.exp(-x) * sum / gammaLog(a);
    }

    private double gammaLog(double x) {
        double[] coef = {76.18009172947146, -86.50532032941677,
                         24.01409824083091, -1.231739572450155,
                         0.1208650973866179e-2, -0.5395239384953e-5};
        double y = x;
        double tmp = x + 5.5;
        tmp -= (x + 0.5) * Math.log(tmp);
        double ser = 1.000000000190015;
        for (int j = 0; j < 6; j++) {
            y += 1.0;
            ser += coef[j] / y;
        }
        return Math.exp(-tmp + Math.log(2.5066282746310005 * ser / x));
    }
}