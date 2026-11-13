import time
import math

class MonteCarloModel:
    # Generador congruencial lineal (Park-Miller) idéntico al de Java
    A = 16807
    M = 2147483647
    SEED = 12345

    def __init__(self, seed=SEED):
        self.seed = seed
        self.state = seed

    def _next_random(self):
        self.state = (self.A * self.state) % self.M
        return self.state / self.M

    def run_simulation(self, sample_sizes):
        self.state = self.seed
        results = []
        for N in sample_sizes:
            start_time = time.time()
            nc = 0
            
            # Guardar puntos para visualización si N es 10000
            save_points = (N == 10000)
            pts_in_x, pts_in_y = [], []
            pts_out_x, pts_out_y = [], []
            
            for _ in range(N):
                x = self._next_random()
                y = self._next_random()
                if x*x + y*y <= 1.0:
                    nc += 1
                    if save_points:
                        pts_in_x.append(x)
                        pts_in_y.append(y)
                else:
                    if save_points:
                        pts_out_x.append(x)
                        pts_out_y.append(y)
                        
            pi_est = 4.0 * nc / N
            end_time = time.time()
            time_ms = (end_time - start_time) * 1000
            error = abs(math.pi - pi_est)
            
            res = {'N': N, 'pi_est': pi_est, 'error': error, 'time_ms': time_ms}
            if save_points:
                res['scatter_data'] = (pts_in_x, pts_in_y, pts_out_x, pts_out_y)
                
            results.append(res)
        return results
