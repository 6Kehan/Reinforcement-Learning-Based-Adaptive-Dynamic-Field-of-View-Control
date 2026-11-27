"""Plot mean FOV restriction across five consecutive EXP2 cycles."""

from __future__ import annotations

import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt
import numpy as np


DEFAULT_INPUT = (
    Path(__file__).resolve().parent
    / "analysis_exp2_closed_loop"
    / "cycle_metrics.csv"
)
DEFAULT_OUTPUT_DIR = (
    Path(__file__).resolve().parent
    / "analysis_exp2_closed_loop"
    / "figures"
)

METHODS = [
    ("RLPolicy", "RL", "#2f6f9f"),
    ("EstimatedSicknessFOV", "Estimated", "#dfa02d"),
    ("FernandesFeinerFOV", "Fernandes", "#6c8f66"),
    ("NoFOVRestriction", "No FOV", "#7b7d7d"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Plot mean normalized FOV restriction across the five "
            "consecutive EXP2 cycles."
        )
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to cycle_metrics.csv.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for the generated figure and plotted data.",
    )
    return parser.parse_args()


def load_cycle_statistics(
    input_path: Path,
) -> dict[str, dict[int, tuple[float, float, int]]]:
    grouped_values: dict[tuple[str, int], list[float]] = defaultdict(list)

    with input_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            method = row["method"]
            cycle = int(row["cycleIndex"]) + 1
            grouped_values[(method, cycle)].append(float(row["cycleMeanMask"]))

    statistics: dict[str, dict[int, tuple[float, float, int]]] = defaultdict(dict)
    for (method, cycle), values in grouped_values.items():
        standard_deviation = stdev(values) if len(values) > 1 else 0.0
        statistics[method][cycle] = (
            mean(values),
            standard_deviation,
            len(values),
        )

    expected_methods = {method for method, _, _ in METHODS}
    for method in expected_methods:
        if set(statistics[method]) != {1, 2, 3, 4, 5}:
            raise ValueError(
                f"Missing cycle data for {method}; expected Cycles 1-5."
            )

    return statistics


def save_plotted_data(
    output_path: Path,
    statistics: dict[str, dict[int, tuple[float, float, int]]],
) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(
            [
                "Method",
                "Cycle",
                "Mean Normalized FOV Restriction",
                "Standard Deviation",
                "Number of Seeds",
            ]
        )
        for method, display_name, _ in METHODS:
            for cycle in range(1, 6):
                value, standard_deviation, sample_size = statistics[method][cycle]
                writer.writerow(
                    [
                        display_name,
                        cycle,
                        f"{value:.9f}",
                        f"{standard_deviation:.9f}",
                        sample_size,
                    ]
                )


def create_figure(
    statistics: dict[str, dict[int, tuple[float, float, int]]],
) -> plt.Figure:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titlesize": 18,
            "axes.labelsize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
            "legend.fontsize": 10.5,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )

    figure, axis = plt.subplots(figsize=(9.2, 5.8), constrained_layout=True)
    cycles = np.arange(1, 6)

    for method, display_name, color in METHODS:
        values = [statistics[method][cycle][0] for cycle in cycles]
        axis.plot(
            cycles,
            values,
            color=color,
            linewidth=2.4,
            marker="o",
            markersize=6.2,
            markerfacecolor=color,
            markeredgecolor=color,
            label=display_name,
            zorder=3,
        )

    axis.set_title(
        "Output Changes Across Five Consecutive Cycles",
        pad=28,
        fontweight="bold",
    )
    axis.set_xlabel("Cycle", labelpad=10)
    axis.set_ylabel(
        "Cycle Mean Normalized FOV Restriction",
        labelpad=13,
    )

    axis.set_xlim(0.95, 5.05)
    axis.set_ylim(-0.01, 0.50)
    axis.set_xticks(cycles)
    axis.set_yticks(np.arange(0.0, 0.51, 0.1))
    axis.yaxis.set_major_formatter(
        plt.FuncFormatter(lambda value, _: "0" if value == 0 else f"{value:.1f}")
    )

    axis.grid(axis="y", color="#dce3e8", linewidth=0.9, alpha=0.85)
    axis.grid(axis="x", visible=False)
    axis.set_axisbelow(True)
    axis.tick_params(axis="both", length=0, colors="#36454f")

    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.spines["left"].set_color("#36454f")
    axis.spines["bottom"].set_color("#36454f")
    axis.spines["left"].set_linewidth(1.0)
    axis.spines["bottom"].set_linewidth(1.0)

    axis.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.075),
        ncol=4,
        frameon=False,
        handlelength=1.4,
        columnspacing=1.8,
        handletextpad=0.5,
    )

    return figure


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    statistics = load_cycle_statistics(input_path)
    save_plotted_data(
        output_dir / "exp2_cycle_mean_fov_restriction_data.csv",
        statistics,
    )

    figure = create_figure(statistics)
    output_stem = output_dir / "exp2_cycle_mean_fov_restriction"
    figure.savefig(output_stem.with_suffix(".png"), dpi=400, bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight")
    plt.close(figure)

    print(f"Input: {input_path}")
    print(f"Output directory: {output_dir}")
    for method, display_name, _ in METHODS:
        values = [statistics[method][cycle][0] for cycle in range(1, 6)]
        print(
            f"{display_name}: "
            + ", ".join(f"{value:.4f}" for value in values)
        )


if __name__ == "__main__":
    main()
