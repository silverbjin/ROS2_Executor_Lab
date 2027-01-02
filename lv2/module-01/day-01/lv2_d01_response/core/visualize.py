"""Generate LV2-D01 response and pole figures."""

from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from core.poles import closed_loop_poles, second_order_poles
from core.response import first_order_step, second_order_step


def make_figures(output_dir: Path) -> list[Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    time = np.linspace(0.0, 8.0, 1601)
    paths: list[Path] = []

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for tau in (0.35, 0.8, 1.4):
        ax.plot(time, first_order_step(time, gain=1.4, tau=tau), label=f"tau={tau:g} s")
    ax.axhline(1.4, color="gray", linestyle="--", linewidth=1)
    ax.set(xlabel="time [s]", ylabel="output", title="First-order step responses")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = output_dir / "first_order.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for zeta in (0.25, 0.55, 0.9, 1.3):
        ax.plot(time, second_order_step(time, omega_n=1.8, zeta=zeta), label=f"zeta={zeta:g}")
    ax.axhline(1.0, color="gray", linestyle="--", linewidth=1)
    ax.set(xlabel="time [s]", ylabel="output", title="Second-order step responses")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = output_dir / "second_order.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    for zeta in (0.25, 0.55, 0.9):
        poles = second_order_poles(omega_n=1.8, zeta=zeta)
        ax.scatter(poles.real, poles.imag, label=f"zeta={zeta:g}")
    ax.axvline(0.0, color="black", linewidth=1)
    ax.axhline(0.0, color="gray", linewidth=0.8)
    ax.set(xlabel="real part", ylabel="imaginary part", title="Second-order poles")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = output_dir / "poles.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)

    fig, ax = plt.subplots(figsize=(5.5, 5.5))
    for kp in (2.0, 6.0, 10.0, 16.0):
        poles = closed_loop_poles(kp)
        ax.scatter(poles.real, poles.imag, label=f"Kp={kp:g}")
    ax.axvline(0.0, color="black", linewidth=1)
    ax.axhline(0.0, color="gray", linewidth=0.8)
    ax.set(xlabel="real part", ylabel="imaginary part", title="Closed-loop pole movement")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    path = output_dir / "gain_sweep.png"
    fig.savefig(path, dpi=160)
    plt.close(fig)
    paths.append(path)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    args = parser.parse_args()
    for path in make_figures(args.output_dir):
        print(path)


if __name__ == "__main__":
    main()
