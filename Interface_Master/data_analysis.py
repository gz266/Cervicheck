import numpy as np
import scipy
from scipy.optimize import curve_fit
from sympy import symbols, diff, lambdify
import config

def fit_calibration(pressures, voltages):
    result = scipy.stats.linregress(pressures, voltages)
    return result.slope, result.intercept, result.rvalue ** 2

def predict_trimester(youngs_modulus):
    """Classify a sweep's Young's modulus (kPa) using the cutoffs in config."""
    if youngs_modulus < config.ABNORMAL_YOUNGS_MODULUS:
        return 'Abnormal'
    if not config.TRIMESTER_YOUNGS_CUTOFFS:
        return 'Normal'
    for lower_bound, trimester in config.TRIMESTER_YOUNGS_CUTOFFS:
        if youngs_modulus >= lower_bound:
            return trimester
    return 'Unknown'

def func(x, a, C):
    return a* C * ((x ** 2) - (1 / x))* np.exp(a * ((x ** 2) + (2 / x) - 3))

def func2(x, m):
    return m*(x-1)

def align_data(strain, stress):
    """
    Aligns the data based on the stretch and strain values.
    
    Parameters:
    strain (1D array): Strain data for the analysis.
    stress (1D array): Stress data for the trial.
    
    Returns:
    aligned_strain (1D array): Aligned strain values.
    aligned_stress (1D array): Aligned stress values.
    """

    strain = np.asarray(strain, dtype=float)
    stress = np.asarray(stress, dtype=float)

    # Avoid deleting entries while iterating (which shifts indices and can skip items).
    # Use boolean masking to keep entries where stress magnitude is >= 0.01
    mask = np.abs(stress) >= 0.01

    # Built-in anchor point: with no pressure applied the tissue is unstretched,
    # so (strain=1, stress=0) always holds. Prepended explicitly rather than relying
    # on index 0 of the incoming arrays, and the mask above has already dropped the
    # zero-stress entries so this cannot be double-counted.
    aligned_strain = np.concatenate(([1.0], strain[mask]))
    aligned_stress = np.concatenate(([0.0], stress[mask]))

    return aligned_strain, aligned_stress


#find linear region of graph (where slope stays constant)
def find_linear_region(strain, stress, error=0.1):
    youngs_strain = [strain[0]]
    youngs_stress = [stress[0]]

    prev_slope = None

    for i in range(1, len(strain)):
        curr_slope = (
            (stress[i] - stress[i-1]) /
            (strain[i] - strain[i-1])
        )

        if prev_slope is None:
            prev_slope = curr_slope
            youngs_strain.append(strain[i])
            youngs_stress.append(stress[i])
            continue

        if abs(prev_slope - curr_slope) <= error:
            youngs_strain.append(strain[i])
            youngs_stress.append(stress[i])
            prev_slope = curr_slope
        else:
            break

    return youngs_strain, youngs_stress

def analyze_data(strain, stress):
    """
    Analyze ONE set of data based on the specified fit type and strain.
    
    Parameters:
    strain (1D array): Strain data for the analysis.
    stress (1D array): Stress data for the trial.
    
    Returns:
    popt (array): Optimal values for the parameters of the fit.
    eff_modulus (float): Effective modulus calculated from the fit parameters.
    """

    # TODO 

    #x = strain
    #y = stress* -1

    
    x = np.asarray(strain, dtype=float)
    y = np.asarray(stress, dtype=float) * -1

    # J-curve fit on ALL points -> a, C, effective modulus
    popt, _ = curve_fit(func, x, y, maxfev=100000)

    # Young's modulus from the linear (toe) region only
    lin_x, lin_y = find_linear_region(x, y)
    popt2, _ = curve_fit(func2, np.asarray(lin_x), np.asarray(lin_y), maxfev=100000)

    eff_modulus = popt[0]*popt[1]*(-0.052*(popt[0]**3)+0.252*(popt[0]**2)+(0.053*popt[0])+1.09)
    youngs_modulus = popt2[0]
    intercept = -popt2[0]

    return popt, eff_modulus, youngs_modulus, intercept

    

  
    
    #fit_values = fit(strain' ,cur_stress',fit_type, 'StartPoint', [1, 1]);
    #coeff = coeffvalues(fit_values)


    #regressResult = scipy.stats.linregress(youngs_strain, youngs_stress)
    #youngs_modulus = regressResult.slope
    #intercept = regressResult.intercept

    return popt, eff_modulus, youngs_modulus, intercept
