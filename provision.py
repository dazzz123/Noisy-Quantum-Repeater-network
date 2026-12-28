"""Hardware allocation for N=8 and p=0.70. All sharpness variables are bounded."""
from itertools import permutations
import numpy as np
from scipy.optimize import minimize
from network import paths, TARGET, threshold


def model(name, tie="forward"):
    routes = list(paths(name, 8, tie=tie))
    nodes = sorted({i for r in routes for i in r[1:-1]})
    mask = np.array([[i in r[1:-1] for i in nodes] for r in routes])
    weights = .7**(1+mask.sum(axis=1))

    def average(x):
        return .5+.5*np.mean(weights*np.where(mask, x, 1).prod(axis=1))
    return nodes, mask.T@weights, average


def allocate(name, tie="forward"):
    nodes, scores, average = model(name, tie)
    m = len(nodes)
    rng = np.random.default_rng(42)
    starts = [np.ones(m), np.full(m, threshold(name, 8, .7))]
    if name == "Ring":
        # The paper shows an adjacent block of four strong repeaters.
        starts.append(np.array([0, .2, 1, 1, 1, 1, .2, 0]))
    starts.extend(rng.uniform(0, 1, (32, m)))
    constraint = dict(type="ineq", fun=lambda x: average(x)-TARGET)
    candidates = []
    for x in starts:
        result = minimize(np.mean, x, bounds=[(0, 1)]*m, method="SLSQP",
                          constraints=constraint, options=dict(ftol=1e-12, maxiter=500))
        if result.success and abs(average(result.x)-TARGET)<1e-8:
            candidates.append(result.x)
    minimum = min(map(np.mean, candidates))
    # Resolve near-degenerate minima by preferring reflection symmetry.
    tied = [x for x in candidates if x.mean() <= minimum+1e-8]
    best = min(tied, key=lambda x: np.linalg.norm(x-x[::-1]))
    return nodes, scores, best, average(best)


def upgrades():
    nodes, scores, average = model("Chain")
    def trajectory(order):
        x = np.full(len(nodes), .5)
        values = [average(x)]
        for i in order:
            x[i] = 1
            values.append(average(x))
        return values
    ranking = np.argsort(-np.round(scores, 12), kind="stable")
    all_orders = np.array([trajectory(o) for o in permutations(range(len(nodes)))])
    return trajectory(ranking), all_orders


if __name__ == "__main__":
    for name in ("Star", "Ring", "Flower2", "Chain"):
        nodes, scores, a, f = allocate(name)
        print(name, a, a.mean(), f)
        if name == "Ring":
            print("reverse", allocate(name, "reverse")[2])
    greedy, random = upgrades()
    times = (random>=TARGET).argmax(axis=1)
    print(greedy, times.mean(), times.max())
