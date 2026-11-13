class MonteCarloView:
    def display_results(self, results):
        print("===============================================================")
        print(f"| {'Resultados de la Simulación de Monte Carlo en Python (MVC)':<59} |")
        print("===============================================================")
        print(f"| {'N':<10} | {'Pi Estimado':<12} | {'Error Abs.':<12} | {'Tiempo (ms)':<12} |")
        print("===============================================================")
        for r in results:
            print(f"| {r['N']:<10} | {r['pi_est']:<12.5f} | {r['error']:<12.5f} | {r['time_ms']:<12.5f} |")
        print("===============================================================\n")
        
        self.show_graph(results)

    def show_graph(self, results):
        try:
            import os
            import matplotlib.pyplot as plt
            import numpy as np
            
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
            
            # --- Panel Izquierdo: Gráfica Scatter Monte Carlo ---
            scatter_res = next((r for r in results if r['N'] == 10000), results[0])
            if 'scatter_data' in scatter_res:
                pts_in_x, pts_in_y, pts_out_x, pts_out_y = scatter_res['scatter_data']
                ax1.scatter(pts_in_x, pts_in_y, color='blue', alpha=0.3, s=2, label='Dentro del círculo')
                ax1.scatter(pts_out_x, pts_out_y, color='red', alpha=0.3, s=2, label='Fuera del círculo')
                
                # Dibujar arco del círculo
                theta = np.linspace(0, np.pi/2, 100)
                ax1.plot(np.cos(theta), np.sin(theta), color='black', linewidth=2)
                
                ax1.set_aspect('equal')
                ax1.set_xlim(0, 1)
                ax1.set_ylim(0, 1)
                ax1.set_title(f"Método Monte Carlo (N={scatter_res['N']})\nPi Est: {scatter_res['pi_est']:.5f}")
                ax1.legend(loc='lower right')
                ax1.grid(True, linestyle='--', alpha=0.5)

            # --- Panel Derecho: Evolución del Error ---
            n_values = [str(r['N']) for r in results]
            errors = [r['error'] for r in results]

            ax2.plot(n_values, errors, marker='o', linestyle='-', color='magenta', linewidth=2)
            for i, txt in enumerate(errors):
                ax2.annotate(f"{txt:.5f}", (n_values[i], errors[i]), 
                             textcoords="offset points", xytext=(0,10), ha='center')
            
            ax2.set_title("Evolución del Error vs Tamaño de Muestra (N)")
            ax2.set_xlabel("Tamaño de Muestra (N)")
            ax2.set_ylabel("Error Absoluto")
            ax2.grid(True, linestyle='--', alpha=0.6)
            
            plt.tight_layout()

            resultados_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados")
            os.makedirs(resultados_dir, exist_ok=True)
            output_path = os.path.join(resultados_dir, "graficas_analisis_python.png")
            plt.savefig(output_path)
            print(f"Gráficas combinadas guardadas en '{output_path}'. Mostrando ventana...")
            plt.show()
            
        except ImportError:
            print("Nota: 'matplotlib' o 'numpy' no están instalados. No se pudieron generar las gráficas.")
            print("Ejecuta: pip install matplotlib numpy")
