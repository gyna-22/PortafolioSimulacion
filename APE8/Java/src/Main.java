import java.io.File;
import modelo.SimulacionModelo;
import vista.SimulacionVista;
import controlador.SimulacionControlador;

/**
 * Punto de entrada principal (Java) - Práctica 08 (APE8) Arquitectura MVC.
 */
public class Main {

    public static void main(String[] args) {
        boolean sinVentana = false;
        int n = 10000;
        long semilla = 42L;

        for (int i = 0; i < args.length; i++) {
            switch (args[i]) {
                case "--sin-ventana":
                    sinVentana = true;
                    break;
                case "--n":
                    if (i + 1 < args.length) {
                        n = Integer.parseInt(args[++i]);
                    }
                    break;
                case "--semilla":
                    if (i + 1 < args.length) {
                        semilla = Long.parseLong(args[++i]);
                    }
                    break;
                default:
                    break;
            }
        }

        // Si se ejecuta desde Java/src, guardar en ../resultados para mantener ordenada la carpeta Java/
        File dirActual = new File(System.getProperty("user.dir"));
        String rutaResultados = dirActual.getName().equals("src") ? "../resultados" : "resultados";

        SimulacionModelo modelo = new SimulacionModelo(n, semilla);
        SimulacionVista vista = new SimulacionVista(rutaResultados, !sinVentana);
        SimulacionControlador controlador = new SimulacionControlador(modelo, vista);

        controlador.ejecutarPracticaCompleta();
    }
}
