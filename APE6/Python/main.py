from src.controller import SimulationController

if __name__ == '__main__':
    SEED = 12345
    A = 1664525
    C = 1013904223
    M = 2**32
    
    N_VALUES = [1000, 10000, 100000, 1000000]
    
    controller = SimulationController(SEED, A, C, M)
    controller.run_simulation(N_VALUES)
