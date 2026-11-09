import time
from src.model import LCGModel, StatisticalTests
from src.view import ConsoleView


class SimulationController:
    def __init__(self, seed, a, c, m):
        self.model = LCGModel(seed, a, c, m)
        self.view = ConsoleView()

    def run_simulation(self, n_values, alpha=0.05):
        self.view.show_message("Ejecutando simulación LCG en Python...")
        summary_list = []

        for n in n_values:
            start_time = time.time()
            numbers = self.model.generate(n)
            end_time = time.time()

            gen_time = end_time - start_time

            # Prueba Chi-cuadrado para obtener el estadístico Pi (Chi2) y su p-value
            chi2_stat, p_val, _ = StatisticalTests.chi_square(numbers)
            pi = chi2_stat
            error = abs(chi2_stat - 9.0)  # Error respecto a los gl = 9
            decision = "No rechaza H0" if p_val >= alpha else "Rechaza H0"

            summary_list.append({
                'n': n,
                'pi': pi,
                'error': error,
                'tiempo': gen_time,
                'decision': decision
            })

        self.view.show_summary_table(summary_list)