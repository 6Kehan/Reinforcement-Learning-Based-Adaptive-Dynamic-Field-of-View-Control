"""Create the Experiment 1 RL mean-restriction heatmap.

The heatmap uses the condition-level aggregate results and displays the mean
normalized FOV restriction for each Motion Level x Visual Level condition.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


DEFAULT_INPUT = (
    Path(__file__).resolve().parent
    / "analysis_exp1_factorial"
    / "condition_aggregate_metrics.csv"
)
DEFAULT_OUTPUT_DIR = (
    Path(__file__).resolve().parent / "analysis_exp1_factorial" / "figures"
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plot the Experiment 1 RL mean normalized FOV restriction."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to condition_aggregate_metrics.csv.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for the generated figure and plotted data.",
    )
    return parser.parse_args()


def load_rl_matrix(input_path: Path) -> tuple[np.ndarray, np.ndarray]:
    means = np.full((3, 3), np.nan, dtype=float)
    standard_deviations = np.full((3, 3), np.nan, dtype=float)

    with input_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            if row["method"] != "RLPolicy":
                continue

            motion_index = int(row["motionLevel"]) - 1
            visual_index = int(row["visualLevel"]) - 1
            means[motion_index, visual_index] = float(row["meanMaskMean"])
            standard_deviations[motion_index, visual_index] = float(
                row["meanMaskSD"]
            )

    if np.isnan(means).any():
        raise ValueError(
            "The input file does not contain all nine RLPolicy M1-M3 x V1-V3 cells."
        )

    return means, standard_deviations


def save_plotted_data(
    output_path: Path, means: np.ndarray, standard_deviations: np.ndarray
) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(
            [
                "Motion Level",
                "Visual Level",
                "Mean Normalized FOV Restriction",
                "Standard Deviation",
                "Number of Runs",
            ]
        )
        for motion_index in range(3):
            for visual_index in range(3):
                writer.writerow(
                    [
                        f"M{motion_index + 1}",
                        f"V{visual_index + 1}",
                        f"{means[motion_index, visual_index]:.9f}",
                        f"{standard_deviations[motion_index, visual_index]:.9f}",
                        5,
                    ]
                )


def create_heatmap(
    means: np.ndarray, standard_deviations: np.ndarray
) -> plt.Figure:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 11,
            "axes.titlesize": 17,
            "axes.labelsize": 12,
            "xtick.labelsize": 11,
            "ytick.labelsize": 11,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )

    color_map = LinearSegmentedColormap.from_list(
        "restriction",
        ["#f4f6ef", "#b8d8ca", "#6eaaa4", "#397f86", "#285d70", "#183b4c"],
    )

    figure, axis = plt.subplots(figsize=(8.0, 7.4), constrained_layout=True)
    image = axis.imshow(
        means,
        cmap=color_map,
        vmin=0.0,
        vmax=0.5,
        interpolation="nearest",
        aspect="equal",
    )

    axis.set_xticks(range(3), labels=["V1", "V2", "V3"])
    axis.set_yticks(range(3), labels=["M1", "M2", "M3"])
    axis.set_xlabel("Visual Complexity", labelpad=8)
    axis.set_ylabel("Motion Intensity", labelpad=8)
    axis.set_title(
        "RL Policy: Mean FOV Restriction",
        pad=23,
        fontweight="bold",
    )
    axis.text(
        0.5,
        1.015,
        "Mean ± SD across five runs",
        transform=axis.transAxes,
        ha="center",
        va="bottom",
        color="#52606d",
        fontsize=10,
    )

    axis.tick_params(axis="both", which="major", length=0)

    for motion_index in range(3):
        for visual_index in range(3):
            value = means[motion_index, visual_index]
            standard_deviation = standard_deviations[
                motion_index, visual_index
            ]
            text_color = "white" if value >= 0.34 else "#102a43"
            axis.text(
                visual_index,
                motion_index - 0.09,
                f"{value:.3f}",
                ha="center",
                va="center",
                color=text_color,
                fontsize=15,
                fontweight="bold",
            )
            axis.text(
                visual_index,
                motion_index + 0.20,
                f"± {standard_deviation:.3f}",
                ha="center",
                va="center",
                color=text_color,
                fontsize=10.5,
            )

    color_bar = figure.colorbar(image, ax=axis, fraction=0.055, pad=0.055)
    color_bar.set_label("Normalized FOV Restriction", labelpad=12)
    color_bar.set_ticks(np.arange(0.0, 0.51, 0.1))
    color_bar.outline.set_linewidth(0.7)

    for spine in axis.spines.values():
        spine.set_visible(False)

    return figure


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    means, standard_deviations = load_rl_matrix(input_path)
    save_plotted_data(
        output_dir / "exp1_rl_mean_restriction_heatmap_data.csv",
        means,
        standard_deviations,
    )

    figure = create_heatmap(means, standard_deviations)
    output_stem = output_dir / "exp1_rl_mean_restriction_heatmap"
    figure.savefig(output_stem.with_suffix(".png"), dpi=400, bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight")
    plt.close(figure)

    print(f"Input: {input_path}")
    print(f"Output directory: {output_dir}")
    print("RL mean normalized FOV restriction matrix:")
    print(np.array2string(means, precision=4))


if __name__ == "__main__":
    main()
