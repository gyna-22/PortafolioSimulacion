package ape6;

public class Main {
    public static void main(String[] args) {
        long SEED = 12345;
        long A = 1664525;
        long C = 1013904223;
        long M = 4294967296L; 
        
        int[] N_VALUES = {1000, 10000, 100000, 1000000};
        
        Controller controller = new Controller(SEED, A, C, M);
        controller.runSimulation(N_VALUES);
    }
}
