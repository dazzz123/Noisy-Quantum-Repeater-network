# Impact of Measurement Noise on Average Teleportation Fidelity of a Quantum Repeater Network

Soumyadip Das, Indranil Chakrabarty and Anindita Bera

## Run the analysis

Use Python 3.12. From the repository root, create a virtual environment and install the dependencies.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install numpy==2.5.4 scipy==1.18.1 matplotlib==3.11.2 Pillow==13.0.0 reportlab==4.4.10
python reproduce.py
```

On Windows PowerShell, use `py -3.12 -m venv .venv` and `.venv\Scripts\Activate.ps1` for the first two commands.

The script writes Figures 1–15 as `generated/fig01.png` through `generated/fig15.png` and Tables I–III as `generated/table_I.csv` through `generated/table_III.csv`. It runs the numerical checks automatically. To check the saved results again, run `python verify.py`.

## Code

- `network.py` computes path multiplicities, average fidelity, derivatives and thresholds. It also enumerates shortest paths independently.
- `provision.py` solves the node allocation problem and evaluates all 720 chain upgrade orders.
- `reproduce.py` runs the analysis and plots the numerical results. The `figures/` scripts draw the schematics, topology comparison and placement diagram.
- `verify.py` checks the three tables at the printed precision, the threshold crossings, node assignments and crossover results. It also checks that each PNG is readable.

## Numerical conventions

The model averages over unordered pairs. Opposite pairs in an even ring have half the multiplicity of the shorter distance classes. For heterogeneous allocation, the route between opposite nodes follows increasing indices modulo 8 from the smaller index. The multistart SLSQP solver uses seed 42, a tolerance of 1e-12 and at most 500 iterations per start. The chain upgrades start at 0.5 and end at 1. Ties in the upgrade order use ascending node index.

The validation uses seed 42 for 200 random tuples and 336 grid cases for flower monotonicity. In Table II, NaN indicates an infeasible target. In Figure 4, infeasible values are displayed at the ceiling of 1. The file `thresholds.csv` reports both the continuous roots and the first grid points above 2/3 on the 501-point grid used for Figure 7.

## Comparison with the paper

- Figure 2 uses the four-petal flower shown in the drawing. The definition k+2 gives k=2, while the caption says k=3.
- Figure 6 shows the complete-graph boundary at p=1/3 for all measurement sharpnesses. The manuscript plot places the guide at λ=1/3.
- Figure 12(c) gives a chain Spearman correlation of 0.87 with ties retained at eight decimal places. The manuscript reports 0.91. The flower gives 1.00.
- Figure 13 uses a display floor of 1e-18 on the logarithmic axis. The CSVs preserve the raw residuals. Their exact values depend on floating-point arithmetic and summation order.
