import java.util.List;
import java.io.File;
import java.io.IOException;
import javax.imageio.ImageIO;
import javax.swing.*;
import java.awt.*;
import java.awt.geom.Ellipse2D;
import java.awt.image.BufferedImage;

public class MonteCarloView {
    public void displayResults(List<MonteCarloModel.Result> results) {
        System.out.println("===============================================================");
        System.out.println("| Resultados de la Simulación de Monte Carlo en Java (MVC)    |");
        System.out.println("===============================================================");
        System.out.printf(java.util.Locale.US, "| %-10s | %-12s | %-12s | %-12s |%n", "N", "Pi Estimado", "Error Abs.", "Tiempo (ms)");
        System.out.println("===============================================================");
        for (MonteCarloModel.Result r : results) {
            System.out.printf(java.util.Locale.US, "| %-10d | %-12.5f | %-12.5f | %-12.5f |%n", r.N, r.pi_est, r.error, r.timeMs);
        }
        System.out.println("===============================================================");
        
        SwingUtilities.invokeLater(() -> showGraph(results));
    }

    private void showGraph(List<MonteCarloModel.Result> results) {
        // Panel Izquierdo: Visualización de Monte Carlo (N=10000)
        MonteCarloModel.Result scatterData = results.stream().filter(r -> r.N == 10000).findFirst().orElse(results.get(0));
        ScatterPanel scatterPanel = new ScatterPanel(scatterData);

        // Panel Derecho: Evolución del Error
        ErrorGraphPanel errorPanel = new ErrorGraphPanel(results);

        // Guardar las gráficas como resultados antes de mostrar la ventana
        savePanelAsImage(scatterPanel, "grafica_montecarlo_java.png");
        savePanelAsImage(errorPanel, "grafica_errores_java.png");

        try {
            JFrame frame = new JFrame("Simulación Monte Carlo - Análisis Java");
            frame.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
            frame.setSize(1000, 500);
            frame.setLocationRelativeTo(null);
            frame.setLayout(new GridLayout(1, 2));
            frame.add(scatterPanel);
            frame.add(errorPanel);
            frame.setVisible(true);
        } catch (HeadlessException e) {
            System.out.println("Entorno sin interfaz gráfica. Las gráficas se guardaron en la carpeta 'resultados'.");
        }
    }

    private void savePanelAsImage(JPanel panel, String fileName) {
        int width = 600;
        int height = 500;
        panel.setSize(width, height);

        BufferedImage image = new BufferedImage(width, height, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g2 = image.createGraphics();
        panel.paint(g2);
        g2.dispose();

        File dir = new File("resultados");
        if (!dir.exists()) {
            dir.mkdirs();
        }

        File output = new File(dir, fileName);
        try {
            ImageIO.write(image, "png", output);
            System.out.println("Gráfica guardada en: " + output.getPath());
        } catch (IOException e) {
            System.err.println("No se pudo guardar la gráfica '" + fileName + "': " + e.getMessage());
        }
    }
    
    // Panel para dibujar los puntos de Monte Carlo
    static class ScatterPanel extends JPanel {
        private MonteCarloModel.Result data;
        public ScatterPanel(MonteCarloModel.Result data) { this.data = data; }
        
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            Graphics2D g2 = (Graphics2D) g;
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            
            int padding = 40;
            int size = Math.min(getWidth(), getHeight()) - 2 * padding;
            
            g2.setColor(Color.WHITE);
            g2.fillRect(padding, padding, size, size);
            
            // Dibujar círculo
            g2.setColor(Color.BLACK);
            g2.drawRect(padding, padding, size, size);
            g2.draw(new Ellipse2D.Double(padding - size, padding, size * 2, size * 2));
            
            // Puntos
            if (data != null) {
                g2.setColor(new Color(255, 0, 0, 100)); // Rojo semi-transparente
                for (int i = 0; i < data.x_out.size(); i++) {
                    int px = padding + (int)(data.x_out.get(i) * size);
                    int py = padding + size - (int)(data.y_out.get(i) * size);
                    g2.fillRect(px, py, 2, 2);
                }
                
                g2.setColor(new Color(0, 0, 255, 100)); // Azul semi-transparente
                for (int i = 0; i < data.x_in.size(); i++) {
                    int px = padding + (int)(data.x_in.get(i) * size);
                    int py = padding + size - (int)(data.y_in.get(i) * size);
                    g2.fillRect(px, py, 2, 2);
                }
            }
            
            g2.setColor(Color.BLACK);
            g2.setFont(new Font("Arial", Font.BOLD, 14));
            g2.drawString("Visualización Método Monte Carlo (N=" + data.N + ")", padding, padding - 10);
            g2.setFont(new Font("Arial", Font.PLAIN, 12));
            g2.drawString("Estimación Pi: " + String.format("%.5f", data.pi_est), padding, padding + size + 20);
        }
    }

    // Panel para dibujar la gráfica de errores
    static class ErrorGraphPanel extends JPanel {
        private List<MonteCarloModel.Result> data;
        public ErrorGraphPanel(List<MonteCarloModel.Result> data) { this.data = data; }
        
        @Override
        protected void paintComponent(Graphics g) {
            super.paintComponent(g);
            Graphics2D g2 = (Graphics2D) g;
            g2.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
            
            int padding = 50;
            int width = getWidth() - 2 * padding;
            int height = getHeight() - 2 * padding;
            
            g2.setColor(Color.BLACK);
            g2.drawLine(padding, padding, padding, padding + height);
            g2.drawLine(padding, padding + height, padding + width, padding + height);
            
            double maxError = data.stream().mapToDouble(r -> r.error).max().orElse(0.1);
            
            g2.setColor(Color.MAGENTA);
            g2.setStroke(new BasicStroke(2.5f));
            int prevX = -1, prevY = -1;
            
            for (int i = 0; i < data.size(); i++) {
                MonteCarloModel.Result r = data.get(i);
                int x = padding + (i * width / (data.size() - 1));
                int y = padding + height - (int) ((r.error / maxError) * height);
                
                g2.fillOval(x - 5, y - 5, 10, 10);
                if (prevX != -1) {
                    g2.drawLine(prevX, prevY, x, y);
                }
                prevX = x; prevY = y;
                
                g2.setColor(Color.BLACK);
                g2.drawString("N=" + r.N, x - 20, padding + height + 20);
                g2.drawString(String.format("%.5f", r.error), x + 5, y - 10);
                g2.setColor(Color.MAGENTA);
            }
            g2.setColor(Color.BLACK);
            g2.setFont(new Font("Arial", Font.BOLD, 14));
            g2.drawString("Evolución del Error Absoluto vs Muestras", padding, padding - 10);
        }
    }
}
