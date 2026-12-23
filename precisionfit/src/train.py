"""Run from the precisionfit directory. All generated files are local by default."""
import argparse
from pathlib import Path

from evaluation import evaluate
from plots import comparison
from specimens import demo_data, load_data


def run(path, output):
    demo = path is None
    data = demo_data() if demo else load_data(path)
    scores, predictions = evaluate(data)
    out = Path(output)
    out.mkdir(parents=True, exist_ok=True)
    label = "Synthetic demo" if demo else "Private experiment"
    for table, filename in [(scores, "cross_validation.csv"), (predictions, "predictions.csv")]:
        table.assign(dataset=label).to_csv(out / filename, index=False)
    comparison(scores, predictions, label, out / "model_comparison.png")
    print(f"{label} | {len(data)} specimens, {data.measurement_count.sum()} initial readings")
    print(scores.to_string(index=False, float_format=lambda x: f"{x:.4f}"))
    return scores


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("workbook", nargs="?", type=Path)
    source.add_argument("--demo", action="store_true", help="Run the independent synthetic example")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    run(args.workbook, args.output or Path("results", "demo" if args.demo else "local"))
