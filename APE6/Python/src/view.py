class ConsoleView:
    @staticmethod
    def show_message(message):
        print(message)

    @staticmethod
    def show_summary_table(results):
        print("\n" + "=" * 85)
        print("            TABLA DE RESULTADOS DE SIMULACIÓN (PYTHON)")
        print("=" * 85)

        # Encabezado con Pi y Decisión
        print(f"{'N':<10} | {'Pi':<12} | {'Error':<12} | {'Tiempo Python':<15} | {'Decisión H0':<15}")
        print("-" * 85)

        # Filas de datos
        for r in results:
            print(
                f"{r['n']:<10} | {r['pi']:<12.6f} | {r['error']:<12.6f} | {r['tiempo']:.6f} s       | {r['decision']:<15}")

        print("=" * 85 + "\n")