"""Punto de entrada principal (Python) - Práctica 08 (APE8) Arquitectura MVC."""

import argparse
from modelo.simulacion_modelo import SimulacionModelo
from vista.simulacion_vista import SimulacionVista
from controlador.simulacion_controlador import SimulacionControlador


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Práctica 08 - Generación de variables aleatorias por Transformada Inversa (Python MVC)"
    )
    parser.add_argument(
        "--sin-ventana",
        action="store_true",
        help="Guarda las gráficas en 'resultados/' sin abrir ventanas emergentes.",
    )
    parser.add_argument(
        "--n",
        type=int,
        default=10000,
        help="Tamaño de la muestra (por defecto: 10000).",
    )
    parser.add_argument(
        "--semilla",
        type=int,
        default=42,
        help="Semilla para reproducibilidad (por defecto: 42).",
    )
    args = parser.parse_args()

    modelo = SimulacionModelo(n=args.n, semilla=args.semilla)
    vista = SimulacionVista(directorio_salida="resultados", mostrar_graficas=not args.sin_ventana)
    controlador = SimulacionControlador(modelo, vista)

    controlador.ejecutar_practica_completa()


if __name__ == "__main__":
    main()
