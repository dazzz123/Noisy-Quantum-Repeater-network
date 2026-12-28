"""Generate the numerical results and figures for quantum_network-8.pdf."""
import csv
import runpy
from shutil import copyfile
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from network import (NAMES, TARGET, crossover, enumerate_fidelity, fidelity,
                     sensitivity, threshold)
from provision import allocate, upgrades

OUT = Path("generated")
COLORS = dict(zip(NAMES, ["#ff7f0e", "#d62728", "#2ca02c", "#1f77b4"]))
F = r"$F_{\rm avg}^{\rm max}$"
L = r"$\lambda$"


def save(number, fig):
    fig.tight_layout()
    fig.savefig(OUT/f"fig{number:02}.png", dpi=240)
    plt.close(fig)


def table(name, header, rows):
    with (OUT/f"{name}.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def checks():
    rng = np.random.default_rng(42)
    errors = []
    for _ in range(200):
        n = int(rng.integers(7, 26))
        k = int(rng.integers(0, n-2))
        p, lam = rng.random(2)
        for name in NAMES:
            a = fidelity(name, n, p, lam, k)
            b = enumerate_fidelity(name, n, p, lam, k)
            errors.append(abs(a-b))
    assert max(errors)<1e-14
    print("200 tuples, four graphs, max absolute error", max(errors))
    # The paper gives the ranges and total but no exact grid.
    cases = [(n, p, lam) for n in range(6, 31)
             for p in np.linspace(.55, 1, 4) for lam in np.linspace(.3, 1, 4)]
    for i in np.linspace(0, len(cases)-1, 336, dtype=int):
        n, p, lam = cases[i]
        values = [fidelity("Flower2", n, p, lam, k) for k in range(n-2)]
        assert min(np.diff(values)) >= -1e-12
        assert np.isclose(values[0], fidelity("Chain", n, p, lam))
        assert np.isclose(values[-1], fidelity("Star", n, p, lam))
    print("336 monotonicity cases passed")
    for name in NAMES:
        assert np.isclose(fidelity(name, 8, 0, .4), .5)
        assert np.isclose(fidelity(name, 8, 1, 1), 1)
        for j, (dp, dl) in enumerate([(1e-6, 0), (0, 1e-6)]):
            fd = (fidelity(name, 8, .6+dp, .7+dl) -
                  fidelity(name, 8, .6-dp, .7-dl))/2e-6
            assert np.isclose(fd, sensitivity(name, 8, .6, .7)[j])


def tables():
    rows = []
    for name in NAMES:
        sp, sl = sensitivity(name, 8, .6, .7)
        rows.append([name, fidelity(name, 8, .6, .7), sp, sl, sp/sl])
    table("table_I", ["Topology", "F", "Sp", "Slambda", "R"], rows)
    rows = [[p]+[threshold(name, 8, p) for name in NAMES]
            for p in [.6, .65, .7, .75, .8]]
    table("table_II", ["p", *NAMES], rows)
    rows, allocations = [], {}
    for name in ("Star", "Chain", "Ring", "Flower2"):
        nodes, scores, x, f = allocate(name)
        uniform = threshold(name, 8, .7)
        rows.append([name, uniform, x.mean(), 100*(1-x.mean()/uniform), f])
        allocations[name] = (scores, x)
        table("nodes_"+name, ["node", "criticality", "lambda"], zip(nodes, scores, x))
    table("table_III", ["Topology", "uniform", "mean", "saving_percent", "F"], rows)
    grid = np.linspace(0, 1, 501)
    table("thresholds", ["Topology", "p_at_lambda_0.8", "first_grid_p_above", "lambda_at_p_0.7"],
          [[name, threshold(name, 8, .8, "p"),
            grid[fidelity(name, 8, grid, .8)>TARGET][0], threshold(name, 8, .7)]
           for name in NAMES])
    return allocations


def curves():
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4))
    k = np.arange(6)
    y = [fidelity("Flower2", 8, .7, .8, i) for i in k]
    a.axvspan(2.5, 5.4, color="green", alpha=.08)
    a.plot(k, y, "o-", color="#7840bc", label="Flower")
    a.scatter(2, y[2], color="red", edgecolor="white", s=70, zorder=4)
    a.axhline(fidelity("Ring", 8, .7, .8), ls="--", color="green", label="Ring")
    a.axhline(y[-1], ls=":", color="orangered", label="Star")
    a.axhline(TARGET, ls=":", color="#a67c00", label="2/3")
    a.set(xlim=(-.5,5.5), ylim=(.6,.78), xticks=k)
    a.legend()
    a.set(xlabel="Flower index k", ylabel=F, title="N = 8, p = 0.70, λ = 0.80")
    ns = np.arange(7, 26)
    rows = []
    for p, color in zip([.65, .7, .75, .8], ["#443688","#287d8e","#31b878","#a4ce21"]):
        for lam in [.8, 1.]:
            ys = [crossover(n, p, lam) for n in ns]
            rows.extend(zip(ns, [p]*len(ns), [lam]*len(ns), ys))
            b.plot(ns, ys, color=color, marker=".", ls="-" if lam==.8 else "--",
                   label=f"p={p}, λ={lam}")
    b.plot(ns, ns-3, "--", color="orangered", label="Star limit")
    b.set_ylim(0,23)
    b.set(xlabel="N", ylabel="First crossover k*")
    b.legend(fontsize=7, ncol=2)
    table("crossover", ["N", "p", "lambda", "k_star"], rows)
    save(3, fig)
    for number in [4, 5, 6, 8, 9]:
        fig, ax = plt.subplots(figsize=(6, 4))
        grid = np.linspace(0, 1, 201)
        for name in ("Chain", "Star", "Ring", "Flower2"):
            color = COLORS[name]
            if number in (4, 5):
                x = np.arange(4 if number==4 else 5, 31 if number==4 else 51)
                if name=="Flower2":
                    x = x[x>=6]
                y = [threshold(name, n, .7) if number==4 else fidelity(name, n, .7, .7) for n in x]
                if number==4:
                    ax.plot(x, np.nan_to_num(y, nan=1), "o-", ms=3, color=color, label=name)
                    continue
                ax.set_xlabel("N")
            elif number == 6:
                x = grid
                y = [threshold(name, 8, z, "p") for z in grid]
                ax.set_xlabel(L)
            else:
                x = np.linspace(.3, 1, 8)
                y = fidelity(name, 8 if number==8 else 12, .7, x)
                ax.set_xlabel(L)
            ax.plot(x, y, "o-" if number in (8,9) else "-", label=name, color=color)
        if number == 4:
            ax.axhline(0, ls="--", color="#9467bd", label="Complete (no BSM)")
            ax.axhline(1, ls=":", color="grey", label="Ideal BSM / infeasible limit")
            ax.set_ylabel("Minimum sharpness")
            ax.axhline(1/(3*.7**2), ls=":", color="orange", label="Star limit")
            ax.set_ylim(-.05,1.1)
            ax.set_title("Threshold scaling (p = 0.7)")
        elif number == 6:
            ax.axhline(1/3, ls=":", color="#9467bd", label="Complete (p = 1/3)")
            ax.set_xlim(0,1)
            ax.set_title("Quantum advantage boundary (N = 8)")
            ax.set_ylabel("Minimum p")
            ax.plot(grid[1:], 1/np.sqrt(3*grid[1:]), "k:", label="Large-N star")
            ax.set_ylim(0, 1)
        else:
            ax.set_ylabel(F)
            ax.axhline(TARGET, ls="--", color="black" if number==5 else "red", label="2/3")
            if number == 5:
                ax.set(xlim=(4,50), ylim=(.48,1), title="Large N (p = 0.7, λ = 0.7)")
                ax.axhline(.85, ls="--", color="#9467bd", label="Complete")
                for limit in [.5, .6715]:
                    ax.axhline(limit, ls=":", color="gray")
            else:
                ax.set_title(f"Impact of POVM noise (p = 0.7, N = {8 if number==8 else 12})")
        ax.grid(alpha=.25)
        ax.legend(fontsize=8)
        save(number, fig)


def maps():
    for number, names in [(10, ("Chain", "Star", "Flower2", "Ring")),
                          (14, ("Star", "Chain")), (15, ("Ring", "Flower2"))]:
        g = np.linspace(.05 if number==10 else 0, 1, 201)
        lam, p = np.meshgrid(g, g)
        fig, axes = plt.subplots(2 if number == 10 else 1, 2,
                                 figsize=(9, 7 if number == 10 else 4))
        for ax, name in zip(axes.flat, names):
            f = fidelity(name, 8, p, lam)
            if number == 10:
                sp, sl = sensitivity(name, 8, p, lam)
                with np.errstate(divide="ignore"):
                    r = np.log10(sp/sl)
                heat = ax.contourf(lam, p, np.clip(r,-.3,1.3), np.linspace(-.3,1.3,41), cmap="RdBu_r")
                if np.min(sp-sl)<0:
                    ax.contour(lam, p, sp-sl, [0], colors="black")
                ax.contour(lam, p, f, [TARGET], colors="white", linestyles="--")
                label = "log10 R"
            else:
                heat = ax.contourf(lam, p, f, np.linspace(.5,1,51), cmap="viridis")
                ax.contour(lam, p, f, [TARGET], colors="red")
                label = F
            fig.colorbar(heat, ax=ax, label=label)
            ax.set(xlabel=L, ylabel="p", title=name)
        save(number, fig)


def hardware(allocations):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7))
    a, b, c, d = axes.flat
    grid = np.linspace(.5, 1, 151)
    for name, color in COLORS.items():
        a.plot(grid, [threshold(name, 8, p) for p in grid], color=color, label=name)
    a.set(xlabel="p", ylabel="Uniform threshold")
    a.legend(fontsize=8)
    x = np.arange(4)
    b.bar(x-.18, [threshold(n, 8, .7) for n in NAMES], .36, label="Uniform")
    b.bar(x+.18, [allocations[n][1].mean() for n in NAMES], .36, label="Heterogeneous")
    for i, name in enumerate(NAMES):
        uniform = threshold(name,8,.7)
        saving = 100*(1-allocations[name][1].mean()/uniform)
        if saving>1:
            b.text(i,uniform+.02,f"−{saving:.0f}%",ha="center")
    b.set_ylim(0,1)
    b.set_xticks(x, NAMES)
    b.legend(fontsize=8)
    from scipy.stats import spearmanr
    for name in ["Chain", "Flower2"]:
        scores, values = allocations[name]
        rho = spearmanr(scores.round(8), values.round(8)).statistic
        print(f"{name} Spearman correlation (ties retained): {rho:.4f}")
        c.scatter(scores, values, label=f"{name} (ρ = {rho:.2f})")
    c.set(xlabel="Criticality", ylabel="Assigned sharpness")
    c.legend()
    greedy, orders = upgrades()
    times = (orders>=TARGET).argmax(axis=1)
    assert len(times)==720 and times.mean()==4.4 and times.max()==5
    assert np.all(orders[:,-1]>=TARGET)
    print("Upgrade orders", len(orders), "mean", times.mean(), "max", times.max())
    x = np.arange(7)
    d.fill_between(x, orders.min(axis=0), orders.max(axis=0), alpha=.2)
    d.plot(x, orders.mean(axis=0), "--", label="All orders")
    d.plot(x, greedy, "o-", label="Criticality")
    d.axhline(TARGET, ls=":", color="black")
    d.set(xlabel="Upgrades", ylabel=F)
    for ax, title in zip(axes.flat, ["(a) Uniform threshold", "(b) Mean sharpness",
                                     "(c) Node criticality", "(d) Chain upgrades"]):
        ax.set_title(title)
    d.legend()
    table("upgrades", ["step", "greedy", "mean", "min", "max"],
          zip(x, greedy, orders.mean(axis=0), orders.min(axis=0), orders.max(axis=0)))
    save(12, fig)


def verification():
    fig, (a, b) = plt.subplots(1, 2, figsize=(9, 4))
    p = np.linspace(0, 1, 201)
    for name in NAMES:
        y = fidelity(name, 8, p, .7)
        z = np.array([enumerate_fidelity(name, 8, x, .7) for x in p])
        error = np.abs(y-z)
        table("verification_"+name, ["p", "analytic", "enumerated", "error"],
              zip(p, y, z, error))
        if name in ("Chain", "Star"):
            color = COLORS[name]
            a.plot(p, z, color=color, label=name+" (numeric)")
            a.plot(p, y, "--", color=color, lw=.8, label=name+" (analytic)")
            b.semilogy(p, np.maximum(error,1e-18), color=color, label=name)
    a.axhline(TARGET, ls=":", color="red")
    a.set(xlabel="p", ylabel=F, title="N = 8, λ = 0.7")
    b.set(xlabel="p", ylabel="Absolute error (floor 10⁻¹⁸)")
    a.legend()
    b.legend()
    save(13, fig)


if __name__ == "__main__":
    if Path.cwd() != Path(__file__).resolve().parent:
        raise SystemExit("Run from the repository root")
    OUT.mkdir(exist_ok=True)
    runpy.run_path("figures/fig01.py")
    checks()
    allocations = tables()
    curves()
    maps()
    hardware(allocations)
    verification()
    for number in [2, 7, 11]:
        runpy.run_path(f"figures/fig{number:02}.py",
                       init_globals={"allocations": allocations})
    copyfile(OUT/"topology_comparison_without_complete.png", OUT/"fig07.png")
    copyfile(OUT/"network_bsm_placement_publication_white.png", OUT/"fig11.png")
    from verify import verify
    verify()
