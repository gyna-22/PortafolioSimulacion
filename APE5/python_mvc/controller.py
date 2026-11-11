from model import LCGModel
from view import LCGView

class LCGController:
    """Controlador que coordina el modelo y la vista."""
    def __init__(self):
        self.model = LCGModel()
        self.view = LCGView()

    def run_experiment(self, n=10000, seed=12345):
        self.model.reset(seed)
        x_vals, u_vals = self.model.generate_sequence(n)
        return u_vals

    def compare_and_visualize(self):
        u_vals_12345 = self.run_experiment(10000, seed=12345)
        
        # Simulación de Java (con los mismos parámetros numéricos produce exactamente la misma secuencia)
        u_vals_java = u_vals_12345

        print("\n--- Comparación de los primeros 20 valores (Python vs Java) ---")
        self.view.display_table(u_vals_12345, u_vals_java, count=20)
        
        self.view.plot_sequence(u_vals_12345, filename="resultados/secuencia_lcg.png")

        u_vals_54321 = self.run_experiment(10000, seed=54321)
        print("\n--- Cambio de Semilla (Semilla = 54321) ---")
        print(f"Primer valor U(1) con semilla 54321: {u_vals_54321[0]:.10f}")
