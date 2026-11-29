package vista;

import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.Font;
import java.awt.FontMetrics;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.OutputStreamWriter;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Scanner;
import javax.imageio.ImageIO;
import javax.swing.ImageIcon;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JScrollPane;
import javax.swing.SwingUtilities;
import modelo.SimulacionModelo;
import modelo.SimulacionModelo.DatosComparacionDistribucion;
import modelo.SimulacionModelo.FilaTablaLambda;
import modelo.SimulacionModelo.ResultadoEstadisticas;
import modelo.SimulacionModelo.ResultadoExperimentoLambdas;
import modelo.SimulacionModelo.ResultadoTransformada;
import modelo.SimulacionModelo.ResultadoUniformes;

/**
 * Módulo Vista (Java): Presentación de resultados en consola, tablas CSV y gráficas PNG/Swing.
 */
public class SimulacionVista {

    private final String directorioSalida;
    private final boolean mostrarGraficas;
    private final Scanner scanner;

    public SimulacionVista(String directorioSalida, boolean mostrarGraficas) {
        this.directorioSalida = directorioSalida;
        this.mostrarGraficas = mostrarGraficas;
        this.scanner = new Scanner(System.in);
        File dir = new File(directorioSalida);
        if (!dir.exists()) {
            dir.mkdirs();
        }
    }

    public void mostrarMensaje(String mensaje) {
        System.out.println("\n[INFO] " + mensaje);
    }

    public void mostrarError(String mensaje) {
        System.out.println("\n[ERROR] " + mensaje);
    }

    public void mostrarResultadosUniformes(ResultadoUniformes datos) {
        System.out.println("\n--- 1. GENERACIÓN DE VARIABLES UNIFORMES U(0, 1) ---");
        System.out.printf(Locale.US, "Cantidad de datos (N):   %d%n", datos.n);
        System.out.printf(Locale.US, "Media experimental:      %.6f (Teórica: %.6f)%n",
                datos.mediaExperimental, datos.mediaTeorica);
        System.out.printf(Locale.US, "Varianza experimental:   %.6f (Teórica: %.6f)%n",
                datos.varianzaExperimental, datos.varianzaTeorica);

        BufferedImage img = graficarHistogramaConCurva(
                new double[][]{datos.muestra},
                new int[]{30},
                new Color[]{new Color(43, 108, 176, 190)},
                new String[]{"Histograma empírico U(0,1)"},
                new double[][]{{0.0, 1.0}},
                new double[][]{{1.0, 1.0}},
                new Color[]{new Color(197, 48, 48)},
                new String[]{"Densidad teórica f(u) = 1"},
                0.0,
                1.0,
                1.25,
                "Distribución Uniforme U(0, 1) (N = " + datos.n + ")",
                "u",
                "Densidad de probabilidad"
        );

        guardarYMostrarImagen(img, "01_histograma_uniforme.png", "Distribución Uniforme U(0,1)");
    }

    public void mostrarResultadosTransformada(ResultadoTransformada datos) {
        System.out.printf(Locale.US, "%n--- 2. TRANSFORMADA INVERSA (EXPONENCIAL, λ = %.1f) ---%n", datos.lambda);
        System.out.printf("Cantidad de datos generados: %d%n", datos.cantidad);
        System.out.println("Primeros 10 valores generados:");
        for (int i = 0; i < datos.primeros10.length; i++) {
            System.out.printf(Locale.US, "  X[%2d] = %.6f%n", i + 1, datos.primeros10[i]);
        }
    }

    public void mostrarComparacionDistribucion(DatosComparacionDistribucion datos) {
        double lam = datos.lambda;
        System.out.printf(Locale.US, "%n--- 3. HISTOGRAMA EXPONENCIAL VS. DENSIDAD TEÓRICA (λ = %.1f) ---%n", lam);

        double xMax = datos.xTeorico[datos.xTeorico.length - 1];
        double yMax = lam * 1.15;

        BufferedImage img = graficarHistogramaConCurva(
                new double[][]{datos.muestra},
                new int[]{50},
                new Color[]{new Color(49, 151, 149, 180)},
                new String[]{"Muestra empírica (N = " + datos.muestra.length + ")"},
                new double[][]{datos.xTeorico},
                new double[][]{datos.yTeorico},
                new Color[]{new Color(197, 48, 48)},
                new String[]{String.format(Locale.US, "Densidad teórica f(x) = %.1f·e^(-%.1fx)", lam, lam)},
                0.0,
                xMax,
                yMax,
                String.format(Locale.US, "Distribución Exponencial: Empírica vs. Teórica (λ = %.1f)", lam),
                "x",
                "Densidad de probabilidad f(x)"
        );

        guardarYMostrarImagen(img, "02_exponencial_vs_teorica.png", "Exponencial vs. Teórica");
    }

    public void mostrarComparacionEstadisticas(ResultadoEstadisticas stats) {
        System.out.printf(Locale.US, "%n--- 4. COMPARACIÓN DE MEDIDAS ESTADÍSTICAS (λ = %.1f) ---%n", stats.lambda);
        System.out.printf(Locale.US, "Media experimental:      %.6f%n", stats.mediaExperimental);
        System.out.printf(Locale.US, "Media teórica (1/λ):     %.6f%n", stats.mediaTeorica);
        System.out.printf(Locale.US, "Error porcentual media:  %.2f%%%n", stats.errorMediaPct);
        System.out.println("---------------------------------------------");
        System.out.printf(Locale.US, "Varianza experimental:   %.6f%n", stats.varianzaExperimental);
        System.out.printf(Locale.US, "Varianza teórica (1/λ²): %.6f%n", stats.varianzaTeorica);
        System.out.printf(Locale.US, "Error porcentual var.:   %.2f%%%n", stats.errorVarianzaPct);
    }

    public void mostrarExperimentoLambdas(ResultadoExperimentoLambdas datos) {
        System.out.println("\n--- 5. EXPERIMENTACIÓN CON DIFERENTES VALORES DE λ ---");
        System.out.printf("%-6s %-15s %-20s %-18s %-24s%n",
                "λ", "Media teórica", "Media experimental",
                "Varianza teórica", "Varianza experimental");
        for (FilaTablaLambda fila : datos.tabla) {
            System.out.printf(Locale.US, "%-6.1f %-15.4f %-20.4f %-18.4f %-24.4f%n",
                    fila.lambda,
                    fila.mediaTeorica,
                    fila.mediaExperimental,
                    fila.varianzaTeorica,
                    fila.varianzaExperimental);
        }

        File archivoCsv = new File(directorioSalida, "tabla_comparativa_lambdas.csv");
        try (BufferedWriter writer = new BufferedWriter(
                new OutputStreamWriter(new FileOutputStream(archivoCsv), StandardCharsets.UTF_8))) {
            writer.write("\uFEFFλ,Media teórica,Media experimental,Varianza teórica,Varianza experimental");
            writer.newLine();
            for (FilaTablaLambda fila : datos.tabla) {
                writer.write(String.format(Locale.US, "%.1f,%.4f,%.4f,%.4f,%.4f",
                        fila.lambda,
                        fila.mediaTeorica,
                        fila.mediaExperimental,
                        fila.varianzaTeorica,
                        fila.varianzaExperimental));
                writer.newLine();
            }
            System.out.println("\nTabla guardada en: " + archivoCsv.getPath());
        } catch (IOException e) {
            mostrarError("No se pudo guardar el archivo CSV: " + e.getMessage());
        }

        int k = datos.tasas.length;
        double[][] muestrasArr = new double[k][];
        int[] binsArr = new int[k];
        Color[] coloresHist = new Color[k];
        String[] etiquetasHist = new String[k];
        double[][] xCurvas = new double[k][];
        double[][] yCurvas = new double[k][];
        Color[] coloresLinea = new Color[k];
        String[] etiquetasLinea = new String[k];

        Color[] paletaBase = {
            new Color(43, 108, 176),
            new Color(56, 161, 105),
            new Color(214, 158, 46)
        };

        double xLimite = 0.0;
        double yLimite = 0.0;
        for (int idx = 0; idx < k; idx++) {
            double lam = datos.tasas[idx];
            double[] muestra = datos.muestras.get(lam);
            Color base = paletaBase[idx % paletaBase.length];

            double p99 = SimulacionModelo.calcularPercentil(muestra, 99.0);
            xLimite = Math.max(xLimite, p99);
            yLimite = Math.max(yLimite, lam * 1.1);

            muestrasArr[idx] = muestra;
            binsArr[idx] = 60;
            coloresHist[idx] = new Color(base.getRed(), base.getGreen(), base.getBlue(), 115);
            etiquetasHist[idx] = String.format(Locale.US, "λ = %.1f (Media teo. = %.2f)", lam, 1.0 / lam);

            int pts = 400;
            double[] xg = new double[pts];
            double[] yg = new double[pts];
            for (int j = 0; j < pts; j++) {
                xg[j] = p99 * j / (pts - 1);
                yg[j] = lam * Math.exp(-lam * xg[j]);
            }
            xCurvas[idx] = xg;
            yCurvas[idx] = yg;
            coloresLinea[idx] = base;
            etiquetasLinea[idx] = null;
        }

        xLimite = Math.min(xLimite, 12.0);
        BufferedImage img = graficarHistogramaConCurva(
                muestrasArr,
                binsArr,
                coloresHist,
                etiquetasHist,
                xCurvas,
                yCurvas,
                coloresLinea,
                etiquetasLinea,
                0.0,
                xLimite,
                yLimite,
                "Comparación de Distribuciones Exponenciales para Distintos Valores de λ",
                "x",
                "Densidad de probabilidad f(x)"
        );

        guardarYMostrarImagen(img, "03_comparacion_lambdas.png", "Comparación de Valores de Lambda");
    }

    private BufferedImage graficarHistogramaConCurva(
            double[][] muestras,
            int[] numBins,
            Color[] coloresBarras,
            String[] etiquetasBarras,
            double[][] xCurvas,
            double[][] yCurvas,
            Color[] coloresLineas,
            String[] etiquetasLineas,
            double xMin,
            double xMax,
            double yMax,
            String titulo,
            String ejeX,
            String ejeY) {

        int width = 920;
        int height = 560;
        int left = 85;
        int right = 40;
        int top = 60;
        int bottom = 70;
        int plotW = width - left - right;
        int plotH = height - top - bottom;

        BufferedImage img = new BufferedImage(width, height, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g2 = img.createGraphics();
        g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g2.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);

        // Fondo blanco
        g2.setColor(Color.WHITE);
        g2.fillRect(0, 0, width, height);

        // Cuadrícula y marcas en ejes
        int numTicks = 6;
        g2.setFont(new Font("SansSerif", Font.PLAIN, 12));
        FontMetrics fmTick = g2.getFontMetrics();

        for (int i = 0; i <= numTicks; i++) {
            double frac = (double) i / numTicks;
            int px = left + (int) Math.round(frac * plotW);
            int py = top + plotH - (int) Math.round(frac * plotH);

            g2.setColor(new Color(230, 232, 236));
            g2.drawLine(px, top, px, top + plotH);
            g2.drawLine(left, py, left + plotW, py);

            double valX = xMin + frac * (xMax - xMin);
            String txtX = String.format(Locale.US, "%.2f", valX);
            g2.setColor(new Color(60, 60, 60));
            g2.drawString(txtX, px - fmTick.stringWidth(txtX) / 2, top + plotH + 20);

            double valY = frac * yMax;
            String txtY = String.format(Locale.US, "%.2f", valY);
            g2.drawString(txtY, left - fmTick.stringWidth(txtY) - 10, py + fmTick.getAscent() / 2 - 2);
        }

        // Dibujar histogramas (densidad)
        g2.setClip(left, top, plotW, plotH);
        for (int s = 0; s < muestras.length; s++) {
            double[] datos = muestras[s];
            int bins = numBins[s];
            double anchoBin = (xMax - xMin) / bins;
            int[] conteos = new int[bins];

            for (double v : datos) {
                if (v >= xMin && v <= xMax) {
                    int b = (int) ((v - xMin) / anchoBin);
                    if (b == bins) {
                        b = bins - 1;
                    }
                    if (b >= 0 && b < bins) {
                        conteos[b]++;
                    }
                }
            }

            for (int b = 0; b < bins; b++) {
                double densidad = conteos[b] / (datos.length * anchoBin);
                int barX = left + (int) Math.round((b * anchoBin) / (xMax - xMin) * plotW);
                int barNextX = left + (int) Math.round(((b + 1) * anchoBin) / (xMax - xMin) * plotW);
                int barW = Math.max(1, barNextX - barX);
                int barH = (int) Math.round((densidad / yMax) * plotH);
                int barY = top + plotH - barH;

                g2.setColor(coloresBarras[s]);
                g2.fillRect(barX, barY, barW, barH);
                g2.setColor(new Color(255, 255, 255, 160));
                g2.drawRect(barX, barY, barW, barH);
            }
        }

        // Dibujar curvas teóricas
        g2.setStroke(new BasicStroke(2.4f));
        for (int c = 0; c < xCurvas.length; c++) {
            double[] xc = xCurvas[c];
            double[] yc = yCurvas[c];
            if (xc == null || yc == null || xc.length < 2) {
                continue;
            }
            Path2D.Double path = new Path2D.Double();
            for (int i = 0; i < xc.length; i++) {
                double px = left + ((xc[i] - xMin) / (xMax - xMin)) * plotW;
                double py = top + plotH - (yc[i] / yMax) * plotH;
                if (i == 0) {
                    path.moveTo(px, py);
                } else {
                    path.lineTo(px, py);
                }
            }
            g2.setColor(coloresLineas[c]);
            g2.draw(path);
        }
        g2.setClip(null);

        // Marco del área de gráfico
        g2.setStroke(new BasicStroke(1.2f));
        g2.setColor(new Color(45, 55, 72));
        g2.drawRect(left, top, plotW, plotH);

        // Título y etiquetas de ejes
        g2.setFont(new Font("SansSerif", Font.BOLD, 16));
        FontMetrics fmTitle = g2.getFontMetrics();
        g2.drawString(titulo, left + (plotW - fmTitle.stringWidth(titulo)) / 2, 35);

        g2.setFont(new Font("SansSerif", Font.BOLD, 13));
        FontMetrics fmAxis = g2.getFontMetrics();
        g2.drawString(ejeX, left + (plotW - fmAxis.stringWidth(ejeX)) / 2, height - 20);

        Graphics2D g2Rot = (Graphics2D) g2.create();
        g2Rot.rotate(-Math.PI / 2.0);
        g2Rot.drawString(ejeY, -(top + plotH / 2 + fmAxis.stringWidth(ejeY) / 2), 25);
        g2Rot.dispose();

        // Leyenda en esquina superior derecha
        int itemsLeyenda = 0;
        for (String et : etiquetasBarras) {
            if (et != null) itemsLeyenda++;
        }
        for (String et : etiquetasLineas) {
            if (et != null) itemsLeyenda++;
        }

        if (itemsLeyenda > 0) {
            g2.setFont(new Font("SansSerif", Font.PLAIN, 12));
            FontMetrics fmLeg = g2.getFontMetrics();
            int maxAnchoTexto = 0;
            for (String et : etiquetasBarras) {
                if (et != null) maxAnchoTexto = Math.max(maxAnchoTexto, fmLeg.stringWidth(et));
            }
            for (String et : etiquetasLineas) {
                if (et != null) maxAnchoTexto = Math.max(maxAnchoTexto, fmLeg.stringWidth(et));
            }

            int boxW = maxAnchoTexto + 55;
            int boxH = itemsLeyenda * 22 + 14;
            int boxX = left + plotW - boxW - 14;
            int boxY = top + 14;

            g2.setColor(new Color(255, 255, 255, 235));
            g2.fillRoundRect(boxX, boxY, boxW, boxH, 8, 8);
            g2.setColor(new Color(180, 185, 195));
            g2.drawRoundRect(boxX, boxY, boxW, boxH, 8, 8);

            int curY = boxY + 20;
            for (int i = 0; i < etiquetasBarras.length; i++) {
                if (etiquetasBarras[i] == null) continue;
                g2.setColor(coloresBarras[i]);
                g2.fillRect(boxX + 12, curY - 11, 22, 12);
                g2.setColor(Color.DARK_GRAY);
                g2.drawString(etiquetasBarras[i], boxX + 42, curY);
                curY += 22;
            }
            g2.setStroke(new BasicStroke(2.4f));
            for (int i = 0; i < etiquetasLineas.length; i++) {
                if (etiquetasLineas[i] == null) continue;
                g2.setColor(coloresLineas[i]);
                g2.drawLine(boxX + 12, curY - 5, boxX + 34, curY - 5);
                g2.setColor(Color.DARK_GRAY);
                g2.drawString(etiquetasLineas[i], boxX + 42, curY);
                curY += 22;
            }
        }

        g2.dispose();
        return img;
    }

    private void guardarYMostrarImagen(BufferedImage img, String nombreArchivo, String tituloVentana) {
        File archivo = new File(directorioSalida, nombreArchivo);
        try {
            ImageIO.write(img, "png", archivo);
            System.out.println("Gráfica guardada en: " + archivo.getPath());
        } catch (IOException e) {
            mostrarError("No se pudo guardar la imagen " + nombreArchivo + ": " + e.getMessage());
        }

        if (mostrarGraficas) {
            SwingUtilities.invokeLater(() -> {
                JFrame frame = new JFrame("APE8 Java - " + tituloVentana);
                frame.setDefaultCloseOperation(JFrame.DISPOSE_ON_CLOSE);
                frame.add(new JScrollPane(new JLabel(new ImageIcon(img))));
                frame.pack();
                frame.setLocationRelativeTo(null);
                frame.setVisible(true);
            });
        }
    }
}
