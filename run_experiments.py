"""Run the five required experiments in leak-safe order."""
from experiments.experiment_01 import run as experiment_01
from experiments.experiment_02 import run as experiment_02
from experiments.experiment_03 import run as experiment_03
from experiments.experiment_04 import run as experiment_04
from experiments.experiment_05 import run as experiment_05
from scripts.generate_analysis import run as generate_analysis


if __name__ == "__main__":
    print("Analysis examples:", generate_analysis()["image_id"])
    print("Experiment 1 rows:", experiment_01())
    print("Experiment 2 rows:", experiment_02())
    print("Experiment 3 rows:", experiment_03())
    count, selected = experiment_04()
    print(f"Experiment 4 rows: {count}; frozen pipeline: {selected}")
    print("Experiment 5 held-out rows:", experiment_05())
