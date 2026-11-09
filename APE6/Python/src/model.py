import math
import scipy.stats as stats

class LCGModel:
    def __init__(self, seed, a, c, m):
        self.seed = seed
        self.a = a
        self.c = c
        self.m = m

    def generate(self, n):
        numbers = []
        x = self.seed
        for _ in range(n):
            x = (self.a * x + self.c) % self.m
            numbers.append(x / self.m)
        return numbers

class StatisticalTests:
    @staticmethod
    def chi_square(numbers, k=10):
        n = len(numbers)
        expected = n / k
        observed = [0] * k
        for num in numbers:
            index = int(num * k)
            if index == k: index -= 1
            observed[index] += 1
            
        chi2 = sum(((o - expected) ** 2) / expected for o in observed)
        df = k - 1
        p_value = 1 - stats.chi2.cdf(chi2, df)
        return chi2, p_value, df

    @staticmethod
    def kolmogorov_smirnov(numbers):
        n = len(numbers)
        sorted_nums = sorted(numbers)
        d_max = 0
        for i, num in enumerate(sorted_nums):
            d_plus = ((i + 1) / n) - num
            d_minus = num - (i / n)
            d_max = max(d_max, d_plus, d_minus)
        
        _, p_value = stats.kstest(numbers, 'uniform')
        return d_max, p_value
