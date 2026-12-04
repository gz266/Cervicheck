from data_analysis import analyze_data 
from data_analysis import find_linear_region
import numpy as np
from data_analysis import func, func2
import matplotlib.pyplot as plt



stress = [0, -1.03, -7.03, -10.04, -15.05, -20.99, -37.82] 

strain = [1, 1.3375, 1.83, 2, 2.16, 2.33, 2.5]

x = np.array(strain, dtype=float)
y = np.array(stress, dtype=float) * -1
popt, eff_mod, youngs_mod, intercept = analyze_data(x, stress)
lin_x, lin_y = find_linear_region(x, y)

print(f"a = {popt[0]:.4f}, C = {popt[1]:.4f}")
print(f"Effective modulus: {eff_mod:.3f}")
print(f"Young's modulus:   {youngs_mod:.3f} kPa")
print(f"Linear region:     {len(lin_x)} points, strain {lin_x[0]} to {lin_x[-1]}")

curve_x = np.linspace(1, 2.5, 300)

fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(x, y, c='black', label='Data', zorder=3)
ax.scatter(lin_x, lin_y, s=150, facecolors='none', edgecolors='green',
           linewidths=2, label='Linear region', zorder=4)
ax.plot(curve_x, func(curve_x, *popt), 'r-', label='J-curve fit')
ax.plot(curve_x, func2(curve_x, youngs_mod), 'g--',
        label=f"Young's modulus = {youngs_mod:.2f} kPa")
ax.set_xlabel('Strain ratio')
ax.set_ylabel('Pressure (kPa)')
ax.set_title('Stress-strain curve')
ax.set_ylim(-2, max(y) * 1.1)
ax.legend()
ax.grid(alpha=0.3)
plt.show()
