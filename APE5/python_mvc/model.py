class LCGModel:
    """Modelo del Generador Congruencial Lineal (LCG)."""
    def __init__(self, seed=12345, a=1664525, c=1013904223, m=2**32):
        self.seed = seed
        self.a = a
        self.c = c
        self.m = m
        self.current_x = seed

    def reset(self, seed=None):
        if seed is not None:
            self.seed = seed
        self.current_x = self.seed

    def generate_sequence(self, n=10000):
        self.reset()
        x_values = []
        u_values = []
        for _ in range(n):
            self.current_x = (self.a * self.current_x + self.c) % self.m
            x_values.append(self.current_x)
            u_values.append(self.current_x / self.m)
        return x_values, u_values
