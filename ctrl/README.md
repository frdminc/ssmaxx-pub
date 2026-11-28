# ctrl - LV emulator controller (Phase A0)

Host-side Python skeleton of the controller design in `../docs/ad2-stimulator-build-bible.md` (section 5), for the low-voltage breadboard emulator with resistive dummy loads.

**It has never run on hardware.** Everything verified so far is against the simulated board in `tests/`. Use it on the LV emulator and dummy loads only.

## Layout

```
ctrl/
  pyproject.toml
  emulator/
    config.py       envelope and timing constants (bible, rev 1, or marked assumed)
    programs.py     the ten section 8 programs as data
    envelope.py     validation of programs and operating points
    waveforms.py    charge-balanced shapes, sample rendering, modulation
    scheduler.py    one finite burst per cycle; Channel B strike timing
    pump.py         charge-pump duty trim
    device.py       the only code that calls dwf
    dio.py          DIO budget, readback, digipot writes, mux, heartbeat
    observe.py      record checks, expected-versus-captured, dosimetry
    controller.py   sequences S1 to S4
    faults.py       fault codes
    __main__.py     command line
  tests/
    sim_board.py    simulated board, virtual clock, operator
    fake_dwf.py     stand-in for the dwf module
    conftest.py     the bench fixture
    test_*.py       smoke runs, envelopes, EMULATOR matrix
```

## Tests (no hardware, no dwf)

From this directory, with pytest installed:

```
pytest -q
```

On the build machine, start it through the `bgrun` wrapper. Python 3.11 or newer; no other runtime dependencies.

## Rules the code enforces

- Nothing reaches the generators before the program passes envelope validation at the declared load: 100 mA peak, rate and width ranges per mode, volt-second limit above the 1.32 ms width cap, phases plus gaps at most 0.9 of the period, RMS under the output fuse, and the Channel B voltage, bank and energy limits.
- Generator runs are always finite. A dead host cannot leave an endless waveform configured.
- The heartbeat is written only at the end of a cycle whose checks all passed, 25 to 50 ms apart. A late cycle writes nothing and faults.
- An output burst starts only after the multiplexer address reads back correctly and the scope is armed. (Demagnetising is the one unobserved drive, with the relays inhibited.)
- Every expected pulse must be seen, in limit, or the run faults (`unobserved`).
- Charge and energy are computed and limited separately.
- Stop sends all of its writes first (generators, B trigger, pump, relay inhibit), then judges the evidence and raises alarms. A quiet record is never treated as proof that contacts opened.
- After a fault or USB loss nothing resumes. `reconnect()` ends in SAFE and a program must be armed again, with the operator steps.

## Pointing it at real hardware

1. Install the Digilent WaveForms application (it provides the native library).
2. Install the wrapper into a virtual environment (`pip install dwf`) and run the commands below from this directory.
3. Check the programs for the fitted load: `python -m emulator validate --load-ohm 750`.
4. Run one program: `python -m emulator run --program 6 --load-ohm 750 --seconds 10 --lv-emulator`.
5. Follow the printed prompts: press arm, hold panic, release panic, press arm again.

### Verify on the bench before trusting any result

The simulator encodes these assumptions. Each one can be wrong on a real AD2.

- DIO bit numbers and polarities, in `config.py`:

| DIO | Signal | Safe level (board pull) |
| --- | --- | --- |
| 0 | heartbeat | low |
| 1 | relay inhibit | high (inhibited) |
| 2 | digipot SCK | low |
| 3 | digipot SI | low |
| 4 | digipot CS, A1 | high |
| 5 | digipot CS, A2 | high |
| 6 | pump PWM | low |
| 7 | B trigger | low |
| 8 | mux S0 | low |
| 9 | mux S1 | low |
| 10 | panic sense (input) | high means not pressed |
| 11 | latch status (input) | high means not tripped |

- Multiplexer addresses (A = 0, B = 3), channel baselines used as signatures, and scope and generator scale factors.
- Scope trigger position convention, and the instant the generator trigger fires relative to a channel's wait time.
- USB timing. Each DIO write is a round trip; the digipot writes and a full capture must fit inside the 50 ms heartbeat limit.
- The B gate is timed in software (1.5 ms). USB jitter may break the 2 ms cap, which then faults; a DigitalOut single pulse is the likely replacement. The hardware one-shot remains the real cap.
- Noise floors against the detection thresholds (5 mA on A, 2.5 mA idle on B).

## Known limits of the skeleton

- Output is gated: each cycle plays up to 30 ms and then analyses it, so the delivered pulse rate is below the nominal rate. `AScheduler.events` counts what was really played.
- Program 9 (mixed A and B) validates but is refused at arm: the A relays must open around each strike and one relay-inhibit line cannot do that.
- Several values the bible does not state are assumptions; search for `assumed` in `config.py` and `programs.py`.
- No operator interface for settings, no logging to disk, no ramp-down on stop.

## What the EMULATOR gate means

The Phase A0 gate is: the EMULATOR test matrix of bible section 7 passes, and every fault case ends faulted or `unobserved`, never silently accepted.

`pytest` here runs that matrix against a simulation. It proves the controller logic reacts to each modelled fault: stuck trigger, missing readback, watchdog timeout, host stall, charge versus energy, frozen records, wrong mux address, USB loss with a configured waveform, contacts reading zero, every output line stuck low and high, and the envelopes of all ten programs.

A green run is necessary and **not sufficient**. The gate is passed only after the same faults are injected on the LV breadboard with the real AD2, including measured contact-open time after a host stall (ceiling 250 ms). Nothing here relaxes the later isolation gates.
