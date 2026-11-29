package controlador;

import modelo.SimulacionModelo;
import modelo.SimulacionModelo.DatosComparacionDistribucion;
import modelo.SimulacionModelo.ResultadoEstadisticas;
import modelo.SimulacionModelo.ResultadoExperimentoLambdas;
import modelo.SimulacionModelo.ResultadoTransformada;
import modelo.SimulacionModelo.ResultadoUniformes;
import vista.SimulacionVista;

/**
 * Módulo Controlador (Java): Coordina el flujo entre el Modelo y la Vista.
 */
public class SimulacionControlador {

    private final SimulacionModelo modelo;
    private final SimulacionVista vista;

    public SimulacionControlador(SimulacionModelo modelo, SimulacionVista vista) {
        this.modelo = modelo;
        this.vista = vista;
    }

    public void ejecutarPaso1Uniformes() {
        ResultadoUniformes datos = modelo.generarUniformes();
        vista.mostrarResultadosUniformes(datos);
    }

    public void ejecutarPaso2Transformada(double lam) {
        ResultadoTransformada datos = modelo.aplicarTransformadaInversa(lam);
        vista.mostrarResultadosTransformada(datos);
    }

    public void ejecutarPaso3CompararDistribucion(double lam) {
        DatosComparacionDistribucion datos = modelo.obtenerDatosComparacionDistribucion(lam);
        vista.mostrarComparacionDistribucion(datos);
    }

    public void ejecutarPaso4Estadisticas(double lam) {
        ResultadoEstadisticas stats = modelo.compararEstadisticas(null, lam);
        vista.mostrarComparacionEstadisticas(stats);
    }

    public void ejecutarPaso5ExperimentoLambdas(double[] tasas) {
        ResultadoExperimentoLambdas datos = modelo.experimentarLambdas(
                tasas != null ? tasas : new double[]{0.5, 1.0, 2.0}
        );
        vista.mostrarExperimentoLambdas(datos);
    }

    public void ejecutarPracticaCompleta() {
        ejecutarPaso1Uniformes();
        ejecutarPaso2Transformada(0.5);
        ejecutarPaso3CompararDistribucion(0.5);
        ejecutarPaso4Estadisticas(0.5);
        ejecutarPaso5ExperimentoLambdas(new double[]{0.5, 1.0, 2.0});
        vista.mostrarMensaje("Práctica completa ejecutada con éxito. Revisa la carpeta 'resultados/'.");
    }
}
