public class LCGGenerator {
    public static void main(String[] args) {
        long a = 1664525L;
        long c = 1013904223L;
        long m = (1L << 32); // 2^32
        long seed = 12345L;

        long currentX = seed;

        System.out.println("==========================================================");
        System.out.printf("%-5s | %-25s | %-25s%n", "n", "X(n)", "U(n) Normalizado");
        System.out.println("==========================================================");

        for (int i = 0; i < 20; i++) {
            currentX = (a * currentX + c) % m;
            double u = (double) currentX / m;
            System.out.printf("%-5d | %-25d | %-25.10f%n", (i + 1), currentX, u);
        }
        System.out.println("==========================================================");
    }
}
