import java.util.ArrayList;
import java.util.List;

public class MonteCarloModel {
    // Generador congruencial lineal (Park-Miller) idéntico al de Python
    private static final long A = 16807;
    private static final long M = 2147483647L;
    private static final long SEED = 12345;

    private long state = SEED;

    private double nextRandom() {
        state = (A * state) % M;
        return (double) state / M;
    }

    public static class Result {
        public int N;
        public double pi_est;
        public double error;
        public double timeMs;
        // Para visualización gráfica del método
        public List<Double> x_in = new ArrayList<>();
        public List<Double> y_in = new ArrayList<>();
        public List<Double> x_out = new ArrayList<>();
        public List<Double> y_out = new ArrayList<>();

        public Result(int N, double pi_est, double error, double timeMs) {
            this.N = N; this.pi_est = pi_est; this.error = error; this.timeMs = timeMs;
        }
    }

    public List<Result> runSimulation(int[] sampleSizes) {
        this.state = SEED;
        List<Result> results = new ArrayList<>();
        for (int N : sampleSizes) {
            long startTime = System.nanoTime();
            int nc = 0;
            boolean savePoints = (N == 10000); // Guardar puntos solo para N=10000 para no saturar memoria
            
            Result res = new Result(N, 0, 0, 0);
            
            for (int i = 0; i < N; i++) {
                double x = nextRandom();
                double y = nextRandom();
                if (x * x + y * y <= 1.0) {
                    nc++;
                    if (savePoints) { res.x_in.add(x); res.y_in.add(y); }
                } else {
                    if (savePoints) { res.x_out.add(x); res.y_out.add(y); }
                }
            }
            res.pi_est = 4.0 * nc / N;
            long endTime = System.nanoTime();
            res.timeMs = (endTime - startTime) / 1000000.0;
            res.error = Math.abs(Math.PI - res.pi_est);
            results.add(res);
        }
        return results;
    }
}
