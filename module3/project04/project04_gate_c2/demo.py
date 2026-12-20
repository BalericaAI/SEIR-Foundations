"""Synthetic demo: python demo.py --mode deterministic"""
import argparse
from pathlib import Path
from common.schemas.contracts import IncidentEvent
from crews.runner import run_specialists


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("deterministic", "crewai"), default="deterministic")
    parser.add_argument("--fixture", default="fixtures/incident.json")
    args = parser.parse_args()
    incident = IncidentEvent.model_validate_json(Path(args.fixture).read_text())
    result = run_specialists(incident, mode=args.mode)
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
