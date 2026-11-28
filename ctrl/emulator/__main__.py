"""Command line: validate the programs, or run one on the LV emulator bench."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from . import config
from .controller import Action, Controller
from .envelope import validate_program
from .faults import ArmRefused, ControlFault, EnvelopeError
from .programs import PROGRAMS


class ConsoleOperator:
    """Prints instructions; the person acts on the bench."""

    def instruct(self, action: Action) -> None:
        print(f">>> Operator: {action.value} now", flush=True)


def validate(load_ohm: float) -> int:
    failures = 0
    for number, program in PROGRAMS.items():
        try:
            points = validate_program(program, load_ohm)
            print(f"{number:2d} {program.name}: {len(points)} corners inside the envelopes")
        except EnvelopeError as error:
            failures += 1
            print(f"{number:2d} {program.name}: REFUSED: {error}")
    return 1 if failures else 0


def run(number: int, load_ohm: float, seconds: float) -> int:
    import dwf  # loads the WaveForms library, so only here

    controller = Controller(dwf, ConsoleOperator(), load_ohm)
    try:
        controller.power_up()
        controller.start_program(number)
        report = controller.run(seconds)
    except (ControlFault, ArmRefused, EnvelopeError) as error:
        print(f"FAULT: {error}")
        for alarm in controller.last_stop.alarms if controller.last_stop else []:
            print(f"ALARM: {alarm}")
        return 1
    finally:
        controller.ad2.close()
    print(f"stopped: {report.reason}; totals: {controller.totals}")
    for alarm in report.alarms:
        print(f"ALARM: {alarm}")
    return 1 if report.alarms else 0


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m emulator", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("validate", help="envelope check, no hardware")
    check.add_argument("--load-ohm", type=float, default=config.DEFAULT_LOAD_OHM)
    bench = commands.add_parser("run", help="run one program on the LV emulator")
    bench.add_argument("--program", type=int, required=True, choices=sorted(PROGRAMS))
    bench.add_argument("--load-ohm", type=float, required=True, help="dummy load resistance")
    bench.add_argument("--seconds", type=float, required=True)
    bench.add_argument(
        "--lv-emulator",
        action="store_true",
        required=True,
        help="confirm: low-voltage emulator board with resistive dummy loads only",
    )
    args = parser.parse_args(argv)
    if args.command == "validate":
        return validate(args.load_ohm)
    return run(args.program, args.load_ohm, args.seconds)


if __name__ == "__main__":
    raise SystemExit(main())
