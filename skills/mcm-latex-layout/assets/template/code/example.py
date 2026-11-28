import numpy as np


def ridge_fit(X, y, lam=1e-2):
    """Closed-form ridge regression: argmin ||y - X b||^2 + lam ||b||^2."""
    d = X.shape[1]
    return np.linalg.solve(X.T @ X + lam * np.eye(d), X.T @ y)
