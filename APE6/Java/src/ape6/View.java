package ape6;

public class View {
    public void showMessage(String msg) {
        System.out.println(msg);
    }

    public void showTableHeader() {
        System.out.println("\n" + "=".repeat(85));
        System.out.println("            TABLA DE RESULTADOS DE SIMULACIÓN (JAVA)");
        System.out.println("=".repeat(85));
        System.out.printf("%-10s | %-12s | %-12s | %-15s | %-15s\n",
                          "N", "Pi", "Error", "Tiempo Java", "Decisión H0");
        System.out.println("-".repeat(85));
    }

    public void showTableRow(int n, double pi, double error, double tiempo, String decision) {
        System.out.printf("%-10d | %-12.6f | %-12.6f | %.6f s       | %-15s\n",
                          n, pi, error, tiempo, decision);
    }

    public void showTableFooter() {
        System.out.println("=".repeat(85) + "\n");
    }
}