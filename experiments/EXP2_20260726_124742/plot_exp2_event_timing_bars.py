"""Create EXP2 grouped bar charts for event response and recovery timing."""

from __future__ import annotations

import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import matplotlib.pyplot as plt
import numpy as np


DEFAULT_INPUT = (
    Path(__file__).resolve().parent
    / "analysis_exp2_closed_loop"
    / "event_stability_summary.csv"
)
DEFAULT_OUTPUT_DIR = (
    Path(__file__).resolve().parent
    / "analysis_exp2_closed_loop"
    / "figures"
)

METHODS = [
    ("RLPolicy", "RL", "#2f6f9f"),
    ("EstimatedSicknessFOV", "Estimated", "#dfa53a"),
    ("FernandesFeinerFOV", "Fernandes", "#6f9269"),
]
EVENTS = [
    ("LinearSpeed", "Linear Speed"),
    ("Rotation", "Rotation"),
    ("VisualComplexity", "Visual Complexity"),
    ("Combined", "Combined"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Plot EXP2 response latency and recovery time by event."
    )
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_INPUT,
        help="Path to event_stability_summary.csv.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for generated figures and plotted data.",
    )
    return parser.parse_args()


def parse_optional_float(value: str) -> float | None:
    try:
        parsed = float(value)
    except (TypeError, ValueError):
        return None
    return parsed if math.isfinite(parsed) else None


def load_seed_level_values(
    input_path: Path,
) -> dict[str, dict[tuple[str, str], list[float]]]:
    values: dict[str, dict[tuple[str, str], list[float]]] = {
        "response": defaultdict(list),
        "recovery": defaultdict(list),
    }

    with input_path.open("r", encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            method = row["method"]
            event = row["eventType"]

            response_latency = parse_optional_float(row["meanResponseLatency"])
            if response_latency is not None:
                values["response"][(method, event)].append(response_latency)

            recovery_time = parse_optional_float(row["meanRecoveryTime"])
            if recovery_time is not None:
                values["recovery"][(method, event)].append(recovery_time)

    return values


def summarize(
    seed_level_values: dict[tuple[str, str], list[float]],
) -> dict[tuple[str, str], tuple[float, float, int] | None]:
    summary: dict[tuple[str, str], tuple[float, float, int] | None] = {}
    for method, _, _ in METHODS:
        for event, _ in EVENTS:
            values = seed_level_values.get((method, event), [])
            if not values:
                summary[(method, event)] = None
                continue
            standard_deviation = stdev(values) if len(values) > 1 else 0.0
            summary[(method, event)] = (
                mean(values),
                standard_deviation,
                len(values),
            )
    return summary


def save_summary(
    output_path: Path,
    summary: dict[tuple[str, str], tuple[float, float, int] | None],
    metric_name: str,
) -> None:
    with output_path.open("w", encoding="utf-8", newline="") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(
            ["Method", "Event", f"Mean {metric_name} (s)", "SD (s)", "Seeds"]
        )
        for method, display_method, _ in METHODS:
            for event, display_event in EVENTS:
                result = summary[(method, event)]
                if result is None:
                    writer.writerow(
                        [display_method, display_event, "N/A", "N/A", 0]
                    )
                    continue
                value, standard_deviation, sample_size = result
                writer.writerow(
                    [
                        display_method,
                        display_event,
                        f"{value:.9f}",
                        f"{standard_deviation:.9f}",
                        sample_size,
                    ]
                )


def create_grouped_bar_chart(
    summary: dict[tuple[str, str], tuple[float, float, int] | None],
    title: str,
    y_label: str,
    y_max: float,
    y_tick_step: float,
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
    group_positions = np.arange(len(EVENTS), dtype=float)
    bar_width = 0.22
    offsets = np.array([-bar_width, 0.0, bar_width])

    for method_index, (method, display_method, color) in enumerate(METHODS):
        positions: list[float] = []
        means: list[float] = []
        errors: list[float] = []

        for event_index, (event, _) in enumerate(EVENTS):
            result = summary[(method, event)]
            if result is None:
                continue
            value, standard_deviation, _ = result
            positions.append(group_positions[event_index] + offsets[method_index])
            means.append(value)
            errors.append(standard_deviation)

        axis.bar(
            positions,
            means,
            width=bar_width * 0.82,
            color=color,
            edgecolor="none",
            yerr=errors,
            error_kw={
                "ecolor": "#36454f",
                "elinewidth": 1.1,
                "capsize": 3.5,
                "capthick": 1.1,
            },
            label=display_method,
            zorder=3,
        )

    axis.set_title(title, pad=27, fontweight="bold")
    axis.set_ylabel(y_label, labelpad=12)
    axis.set_xticks(
        group_positions,
        labels=[display_event for _, display_event in EVENTS],
    )
    axis.set_xlim(-0.55, len(EVENTS) - 0.45)
    axis.set_ylim(0.0, y_max)
    axis.set_yticks(np.arange(0.0, y_max + y_tick_step / 2, y_tick_step))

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
        ncol=3,
        frameon=False,
        handlelength=1.2,
        columnspacing=2.2,
        handletextpad=0.5,
    )

    axis.text(
        1.0,
        -0.12,
        "Error bars show SD across four seeds; missing bars indicate N/A.",
        transform=axis.transAxes,
        ha="right",
        va="top",
        color="#52606d",
        fontsize=9.5,
    )

    return figure


def save_figure(figure: plt.Figure, output_stem: Path) -> None:
    figure.savefig(output_stem.with_suffix(".png"), dpi=400, bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".pdf"), bbox_inches="tight")
    figure.savefig(output_stem.with_suffix(".svg"), bbox_inches="tight")
    plt.close(figure)


def print_summary(
    label: str,
    summary: dict[tuple[str, str], tuple[float, float, int] | None],
) -> None:
    print(label)
    for method, display_method, _ in METHODS:
        formatted_values = []
        for event, _ in EVENTS:
            result = summary[(method, event)]
            if result is None:
                formatted_values.append("N/A")
            else:
                value, standard_deviation, _ = result
                formatted_values.append(f"{value:.3f} ± {standard_deviation:.3f}")
        print(f"  {display_method}: " + ", ".join(formatted_values))


def main() -> None:
    args = parse_args()
    input_path = args.input.resolve()
    output_dir = args.output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    seed_level_values = load_seed_level_values(input_path)
    response_summary = summarize(seed_level_values["response"])
    recovery_summary = summarize(seed_level_values["recovery"])

    save_summary(
        output_dir / "exp2_effective_response_latency_by_event_data.csv",
        response_summary,
        "Response Latency",
    )
    save_summary(
        output_dir / "exp2_recovery_time_by_event_data.csv",
        recovery_summary,
        "Recovery Time",
    )

    response_figure = create_grouped_bar_chart(
        response_summary,
        title="Effective Response Latency Across Event Types",
        y_label="Response Latency (s)",
        y_max=8.5,
        y_tick_step=2.0,
    )
    save_figure(
        response_figure,
        output_dir / "exp2_effective_response_latency_by_event",
    )

    recovery_figure = create_grouped_bar_chart(
        recovery_summary,
        title="Recovery Time Across Event Types",
        y_label="Recovery Time (s)",
        y_max=2.1,
        y_tick_step=0.5,
    )
    save_figure(
        recovery_figure,
        output_dir / "exp2_recovery_time_by_event",
    )

    print(f"Input: {input_path}")
    print(f"Output directory: {output_dir}")
    print_summary("Effective response latency:", response_summary)
    print_summary("Recovery time:", recovery_summary)


if __name__ == "__main__":
    main()
