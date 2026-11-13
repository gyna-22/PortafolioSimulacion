public class MonteCarloController {
    private MonteCarloModel model;
    private MonteCarloView view;

    public MonteCarloController(MonteCarloModel model, MonteCarloView view) {
        this.model = model;
        this.view = view;
    }

    public void execute() {
        int[] sizes = {1000, 10000, 100000, 1000000};
        var results = model.runSimulation(sizes);
        view.displayResults(results);
    }
}
