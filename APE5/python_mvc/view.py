import os
import matplotlib.pyplot as plt

class LCGView:
    """Vista para presentar datos y generar gráficos."""
    @staticmethod
    def display_table(python_u, java_u, count=20):
        print("=" * 65)
        print(f"{'n':<5} | {'Python U(n)':<25} | {'Java U(n)':<25}")
        print("=" * 65)
        for i in range(min(count, len(python_u))):
            print(f"{i+1:<5} | {python_u[i]:<25.10f} | {java_u[i]:<25.10f}")
        print("=" * 65)

    @staticmethod
    def plot_sequence(u_values, filename="resultados/secuencia_lcg.png"):
        folder = os.path.dirname(filename)
        if folder:
            os.makedirs(folder, exist_ok=True)

        plt.figure(figsize=(10, 5))
        plt.plot(u_values[:500], marker='o', linestyle='-', markersize=2, alpha=0.7, color='b')
        plt.title("Generador Congruencial Lineal (LCG) - Primeros 500 Valores Normalizados U(n)")
        plt.xlabel("Índice (n)")
        plt.ylabel("U(n) = X(n) / m")
        plt.grid(True, linestyle='--', alpha=0.6)
        plt.savefig(filename)
        plt.close()
        print(f"[+] Gráfico guardado exitosamente en: {filename}")