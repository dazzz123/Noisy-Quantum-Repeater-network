"""Homogeneous path counts and independent graph-based calculations."""
from collections import deque
from math import comb
import numpy as np
from scipy.optimize import brentq

NAMES = ("Star", "Ring", "Flower2", "Chain")
TARGET = 2/3


def counts(name, n, k=2):
    """Distance multiplicities for unordered pairs. Index zero is unused."""
    if n < 3 or name not in NAMES:
        raise ValueError("Need a supported topology and at least three nodes")
    if name == "Star":
        return np.array([0, n-1, comb(n-1, 2)])
    if name == "Ring":
        c = np.full(n//2+1, n)
        c[0] = 0
        if n % 2 == 0:
            c[-1] = n//2
        return c
    k = 0 if name == "Chain" else k
    if not 0 <= k <= n-3:
        raise ValueError("Flower index outside [0,N-3]")
    c = n - np.arange(n-k)
    c[0] = 0
    c[2] += comb(k+1, 2)
    return c


def fidelity(name, n, p, lam, k=2):
    """Scalar or broadcast arrays of p and lambda."""
    c = counts(name, n, k)
    q = np.asarray(p)*lam
    return .5 + p*np.polynomial.polynomial.polyval(q, c[1:])/(2*comb(n, 2))


def sensitivity(name, n, p, lam):
    p = np.asarray(p)
    c = counts(name, n)
    q = np.asarray(p)*lam
    length = np.arange(1, len(c))
    scale = 2*comb(n, 2)
    sp = np.polynomial.polynomial.polyval(q, c[1:]*length)/scale
    sl = (p**2*np.polynomial.polynomial.polyval(q, c[2:]*(length[1:]-1))/scale
          if len(c)>2 else np.zeros_like(q, dtype=float))
    return sp, sl


def threshold(name, n, fixed, variable="lambda"):
    if variable not in ("p", "lambda"):
        raise ValueError("Choose p or lambda")
    def residual(x):
        p, lam = (fixed, x) if variable == "lambda" else (x, fixed)
        return fidelity(name, n, p, lam)-TARGET
    if residual(0) >= 0:
        return 0.
    if residual(1) < 0:
        return np.nan
    return brentq(residual, 0, 1, xtol=1e-13)


def edges(name, n, k=2):
    if n < 3 or name not in NAMES or (name == "Flower2" and not 0 <= k <= n-3):
        raise ValueError("Invalid topology, size or flower index")
    if name == "Star":
        return [(0, i) for i in range(1, n)]
    links = [(i, i+1) for i in range(n-1)]
    if name == "Ring":
        links.append((n-1, 0))
    if name == "Flower2":
        links = links[:n-k-1] + [(1, i) for i in range(n-k, n)]
    return links


def paths(name, n, k=2, tie="forward"):
    """BFS paths, with a choice of arc for the even-ring diameter."""
    if tie not in ("forward", "reverse"):
        raise ValueError("Choose forward or reverse")
    adj = [[] for _ in range(n)]
    for a, b in edges(name, n, k):
        adj[a].append(b)
        adj[b].append(a)
    for start in range(n):
        queue = deque([start])
        routes = {start: [start]}
        while queue:
            node = queue.popleft()
            for nxt in adj[node]:
                if nxt not in routes:
                    routes[nxt] = routes[node]+[nxt]
                    queue.append(nxt)
        for end in range(start+1, n):
            route = routes[end]
            if name == "Ring" and 2*(end-start) == n:
                step = 1 if tie == "forward" else -1
                route = [(start+step*i)%n for i in range(n//2+1)]
            yield route


def enumerate_fidelity(name, n, p, lam, k=2):
    total = 0.
    for route in paths(name, n, k):
        length = len(route)-1
        total += (1+p**length*lam**(length-1))/2
    return total/comb(n, 2)


def crossover(n, p, lam):
    ring = fidelity("Ring", n, p, lam)
    return next((k for k in range(n-2)
                 if fidelity("Flower2", n, p, lam, k) > ring), np.nan)
