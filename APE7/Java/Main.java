public class Main {
    public static void main(String[] args) {
        MonteCarloModel model = new MonteCarloModel();
        MonteCarloView view = new MonteCarloView();
        MonteCarloController controller = new MonteCarloController(model, view);
        controller.execute();
    }
}
