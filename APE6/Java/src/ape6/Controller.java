package ape6;

public class Controller {
    private Model model;
    private View view;
    private long seed, a, c, m;

    public Controller(long seed, long a, long c, long m) {
        this.model = new Model();
        this.view = new View();
        this.seed = seed;
        this.a = a;
        this.c = c;
        this.m = m;
    }

    public void runSimulation(int[] nValues) {
        double alpha = 0.05;
        view.showMessage("Ejecutando simulación LCG...");
        view.showTableHeader();

        for (int n : nValues) {
            long startTime = System.nanoTime();
            double[] numbers = model.generateLCG(seed, a, c, m, n);
            long endTime = System.nanoTime();

            double tiempoSegundos = (endTime - startTime) / 1_000_000_000.0;
            double chi2 = model.calculateChiSquare(numbers, 10);
            double pValue = model.calculateChiSquarePValue(chi2);

            double pi = chi2;
            double error = Math.abs(chi2 - 9.0);
            String decision = (pValue >= alpha) ? "No rechaza H0" : "Rechaza H0";

            view.showTableRow(n, pi, error, tiempoSegundos, decision);
        }

        view.showTableFooter();
    }
}