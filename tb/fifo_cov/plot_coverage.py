import csv
import matplotlib.pyplot as plt

with open("convergence_seed5.csv") as f:
    rows = list(csv.DictReader(f))

transactions = [int(r["Transactions"]) for r in rows]
coverage = [float(r["Coverage"]) for r in rows]

plt.plot(transactions, coverage, label="CRV Coverage")

plt.xlabel("Transactions Checked")
plt.ylabel("Functional Coverage (%)")
plt.title("FIFO Functional Coverage Convergence")
plt.ylim(0, 105)
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.savefig("coverage_curve.png", dpi=300)