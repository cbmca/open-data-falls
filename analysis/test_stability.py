"""Known-answer checks: run with python test_stability.py"""
import numpy as np
from scipy.integrate import solve_ivp
from stability import divergence_curve, slope, walking_window

# Lorenz system: largest Lyapunov exponent is about 0.906 per time unit.
dt = 0.01
f = lambda t, s: [10 * (s[1] - s[0]), s[0] * (28 - s[2]) - s[1], s[0] * s[1] - 8 / 3 * s[2]]
sol = solve_ivp(f, (0, 80), [1, 1, 1], t_eval=np.arange(0, 80, dt), rtol=1e-9, atol=1e-9)
x = sol.y[0][3000:]
lorenz = slope(divergence_curve(x, 5, 11, 100, 300), 50, 200, dt)
print(f"Lorenz exponent {lorenz:.3f} (expected ~0.9)")
assert 0.7 < lorenz < 1.1

# A clean periodic signal should not diverge.
t = np.arange(3000) * dt
periodic = slope(divergence_curve(np.sin(2 * np.pi * 1.0137 * t), 5, 10, 100, 300), 0, 200, dt)
print(f"Sine exponent {periodic:.4f} (expected ~0)")
assert abs(periodic) < 0.05

# Walking detector: a 1.8 Hz step signal is walking, noise is not.
s = np.arange(1000) / 100
assert walking_window(1 + 0.3 * np.sin(2 * np.pi * 1.8 * s)) in range(54, 58)
assert walking_window(1 + 0.3 * np.random.default_rng(0).standard_normal(1000)) is None
print("all checks passed")
