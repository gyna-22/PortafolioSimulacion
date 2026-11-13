class MonteCarloController:
    def __init__(self, model, view):
        self.model = model
        self.view = view

    def execute(self):
        sizes = [1000, 10000, 100000, 1000000]
        results = self.model.run_simulation(sizes)
        self.view.display_results(results)
