#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Equivalent sequential public-API benchmarks; all machine-specific output stays ignored/local."""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
import platform
import subprocess
import sys
import time
import tracemalloc
from collections.abc import Callable
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypeAlias, TypedDict

if TYPE_CHECKING:
    from raven_pnm._json import (
        JsonObject,
    )
    from raven_pnm.file import DecodedMeasurement

from tools.validation.changes import git, snapshot
from tools.validation.codec_golden import fixtures

Operation: TypeAlias = Callable[[], object]
Comparison: TypeAlias = Literal[
    "unestablished", "compatible", "inconclusive", "regression"
]


class BenchmarkAPI(str, Enum):
    """Native and Python public API measurement identities, serialized as stable strings."""

    RUST = "rust"
    PYTHON = "python"


class Distribution(TypedDict):
    """Nanosecond timing distribution for one equivalent public API operation."""

    samples: int
    iterations: int
    minimum_ns: int
    median_ns: int
    maximum_ns: int
    p95_ns: int | None
    mad_ns: int
    throughput_mib_s: float | None


class ApiMeasurement(TypedDict):
    """One API's timed equivalent operations and explicitly scoped memory measurements."""

    api: BenchmarkAPI
    operations: dict[str, Distribution]
    rss_bytes: list[int]
    peak_rss_bytes: int | None
    native_allocation_count: int | None
    python_traced_current_bytes: int | None
    python_traced_peak_bytes: int | None


class FixtureMeasurement(ApiMeasurement):
    """A measured API bound to immutable golden bytes and memory interpretation."""

    file_type: str
    fixture_sha256: str
    input_bytes: int
    memory_finding: str


class BenchmarkReport(TypedDict):
    """Versioned local-only longitudinal report; source identity is separate from compatibility."""

    schema_version: int
    commit: str
    source_sha256: str
    utc: str
    compatibility: str
    machine: JsonObject
    results: list[FixtureMeasurement]
    comparison: Comparison


def api_measurement(value: JsonObject) -> ApiMeasurement:
    """Validate the Rust benchmark driver's fixed result contract before local storage/comparison."""
    from raven_pnm._json import (
        array_value,
        integer,
        object_value,
        optional_integer,
        optional_number,
        text,
    )

    timings: dict[str, Distribution] = {}
    for name, item in object_value(value["operations"]).items():
        fields = object_value(item)
        timings[name] = Distribution(
            samples=integer(fields["samples"]),
            iterations=integer(fields["iterations"]),
            minimum_ns=integer(fields["minimum_ns"]),
            median_ns=integer(fields["median_ns"]),
            maximum_ns=integer(fields["maximum_ns"]),
            p95_ns=optional_integer(fields["p95_ns"]),
            mad_ns=integer(fields["mad_ns"]),
            throughput_mib_s=optional_number(fields["throughput_mib_s"]),
        )
    return ApiMeasurement(
        api=BenchmarkAPI(text(value["api"])),
        operations=timings,
        rss_bytes=[integer(v) for v in array_value(value["rss_bytes"])],
        peak_rss_bytes=optional_integer(value["peak_rss_bytes"]),
        native_allocation_count=optional_integer(value["native_allocation_count"]),
        python_traced_current_bytes=optional_integer(
            value.get("python_traced_current_bytes")
        ),
        python_traced_peak_bytes=optional_integer(
            value.get("python_traced_peak_bytes")
        ),
    )


def load_report(serialized: str) -> BenchmarkReport:
    """Validate local report shape; malformed or obsolete baselines cannot establish acceptance."""
    from raven_pnm._json import array_value, integer, json_object, object_value, text

    value = json_object(serialized)
    if integer(value["schema_version"]) != 1:
        raise ValueError("Unsupported benchmark schema")
    results = []
    for item in array_value(value["results"]):
        row = object_value(item)
        results.append(
            FixtureMeasurement(
                **api_measurement(row),
                file_type=text(row["file_type"]),
                fixture_sha256=text(row["fixture_sha256"]),
                input_bytes=integer(row["input_bytes"]),
                memory_finding=text(row["memory_finding"]),
            )
        )
    return BenchmarkReport(
        schema_version=1,
        commit=text(value["commit"]),
        source_sha256=text(value["source_sha256"]),
        utc=text(value["utc"]),
        compatibility=text(value["compatibility"]),
        machine=object_value(value["machine"]),
        results=results,
        comparison="unestablished",
    )


def distribution(
    operation: Operation, samples: int, iterations: int, size: int
) -> Distribution:
    """Warm before measuring, excluding setup and fixture I/O; retain all repeated-operation costs."""
    operation()
    timings = []
    for _ in range(samples):
        started = time.perf_counter_ns()
        for _ in range(iterations):
            operation()
        timings.append((time.perf_counter_ns() - started) // iterations)
    timings.sort()
    median = timings[len(timings) // 2]
    deviations = sorted(abs(value - median) for value in timings)
    return Distribution(
        samples=samples,
        iterations=iterations,
        minimum_ns=timings[0],
        median_ns=median,
        maximum_ns=timings[-1],
        p95_ns=timings[math.ceil(samples * 0.95) - 1] if samples >= 20 else None,
        mad_ns=deviations[len(deviations) // 2],
        throughput_mib_s=size / 1024**2 / (max(median, 1) / 1e9),
    )


def rss(field: str) -> int | None:
    """Read Linux RSS/HWM in bytes; report unavailable rather than invent cross-platform metrics."""
    try:
        lines = Path("/proc/self/status").read_text().splitlines()
    except OSError:
        return None
    for line in lines:
        fields = line.split()
        if fields[0] == field:
            return int(fields[1]) * 1024
    return None


def first_record(measurement: DecodedMeasurement) -> object:
    """Read the first logical typed record; Python's normal view/cache costs remain visible."""
    from raven_pnm import (
        CmtsUsOfdmaRxMer,
        DsChannelEstimation,
        DsConstellationDisplay,
        DsFecSummary,
        DsHistogram,
        DsModulationProfile,
        DsOfdmRxMer,
        LatencyReport,
        SpectrumAnalysis,
        UsOfdmaPreEq,
        UsOfdmaPreEqLastUpdate,
    )

    if isinstance(
        measurement,
        (
            DsOfdmRxMer,
            CmtsUsOfdmaRxMer,
            DsChannelEstimation,
            DsConstellationDisplay,
            UsOfdmaPreEq,
            UsOfdmaPreEqLastUpdate,
        ),
    ):
        return measurement.samples[0]
    if isinstance(measurement, (DsHistogram, SpectrumAnalysis)):
        return measurement.bins[0]
    if isinstance(measurement, (DsFecSummary, LatencyReport)):
        return measurement.intervals[0]
    if isinstance(measurement, DsModulationProfile):
        return measurement.schemes[0]
    raise ValueError("No typed record benchmark for this family")


def python_benchmark(capture: bytes, full: bool) -> ApiMeasurement:
    """Measure identical logical codec operations through the installed native Python API."""
    from raven_pnm import CodecDocument, ParseFailure

    document = CodecDocument.from_bytes(capture)
    text = document.to_json()
    measurement = document.decode()
    samples, iterations, cycles = (21, 3, 64) if full else (5, 1, 8)
    operations: dict[str, Operation] = {
        "binary_decode": lambda: CodecDocument.from_bytes(capture),
        "typed_record_access": lambda: first_record(measurement),
        "analysis_json": measurement.to_json,
        "codec_json": document.to_json,
        "text_deserialize": lambda: CodecDocument.from_json(text),
        "binary_encode": document.to_bytes,
        "round_trip": lambda: CodecDocument.from_json(
            CodecDocument.from_bytes(capture).to_json()
        ).to_bytes(),
    }
    timings = {
        name: distribution(operation, samples, iterations, len(capture))
        for name, operation in operations.items()
    }
    timings["typed_record_access"]["throughput_mib_s"] = None
    gc.collect()
    tracemalloc.start()
    resident = []
    for _ in range(cycles):
        operations["round_trip"]()
        try:
            CodecDocument.from_json("{}")
        except ParseFailure:
            pass
        gc.collect()
        current = rss("VmRSS:")
        if current is not None:
            resident.append(current)
    allocated, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return ApiMeasurement(
        api=BenchmarkAPI.PYTHON,
        operations=timings,
        rss_bytes=resident,
        peak_rss_bytes=rss("VmHWM:"),
        python_traced_current_bytes=allocated,
        python_traced_peak_bytes=peak,
        native_allocation_count=None,
    )


def compatible_identity(machine: JsonObject) -> str:
    """Fingerprint machine/toolchain/build/workload conditions, intentionally excluding source revision."""
    return hashlib.sha256(json.dumps(machine, sort_keys=True).encode()).hexdigest()


def memory_finding(samples: list[int]) -> str:
    """Report observed late-window stability; RSS growth alone never establishes a leak."""
    if len(samples) < 8:
        return "unavailable_or_insufficient"
    quarter = len(samples) // 4
    earlier, later = samples[-2 * quarter : -quarter], samples[-quarter:]
    if max(earlier) >= min(later) and max(later) >= min(earlier):
        return "observed_late_window_overlap; allocator caching is not a leak"
    return "inconclusive; repeat under compatible load and inspect retained allocations"


def compare(previous: BenchmarkReport | None, current: BenchmarkReport) -> Comparison:
    """Detect only gross repeatable relative regressions against compatible accepted conditions.

    Require median > 2x accepted median, separated six-MAD bands and the current
    minimum above accepted maximum. A warning needs a second independent run
    before blocking. No baseline or overlapping/noisy evidence is not acceptance.
    """
    if previous is None or previous["compatibility"] != current["compatibility"]:
        return "unestablished"
    expected = {(row["api"], row["file_type"]): row for row in previous["results"]}
    warnings = False
    for row in current["results"]:
        prior = expected.get((row["api"], row["file_type"]))
        if prior is None or set(prior["operations"]) != set(row["operations"]):
            return "unestablished"
        if row["rss_bytes"] and prior["rss_bytes"]:
            now_memory = row["rss_bytes"][len(row["rss_bytes"]) // 2 :]
            old_memory = prior["rss_bytes"][len(prior["rss_bytes"]) // 2 :]
            if min(now_memory) > 2 * max(old_memory):
                return "regression"
        for name, now in row["operations"].items():
            before = prior["operations"][name]
            if now["median_ns"] > 2 * before["median_ns"]:
                warnings = True
                if (
                    now["median_ns"] - 6 * now["mad_ns"]
                    > before["median_ns"] + 6 * before["mad_ns"]
                    and now["minimum_ns"] > before["maximum_ns"]
                ):
                    return "regression"
    return "inconclusive" if warnings else "compatible"


def main() -> None:
    """Run bounded smoke/full measurements and retain private local candidates/history.

    --accept-baseline explicitly accepts the supplied local report; normal runs
    never replace an accepted baseline or publish detailed timing/machine data.
    """
    from raven_pnm._json import json_object

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    parser.add_argument("--accept-baseline", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    destination = root / "local/benchmarks/pnm-codec"
    subprocess.run(
        [
            "git",
            "-C",
            str(root),
            "check-ignore",
            "-q",
            str(destination / "history.jsonl"),
        ],
        check=True,
    )
    for path in (
        root / "local",
        root / "local/benchmarks",
        destination,
        destination / "reports",
    ):
        if path.is_symlink():
            raise ValueError(
                "Private benchmark storage must not follow directory redirects"
            )
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "reports").mkdir(exist_ok=True)
    if args.accept_baseline is not None:
        source = args.accept_baseline.resolve()
        if (
            not source.is_relative_to((destination / "reports").resolve())
            or source.is_symlink()
        ):
            raise ValueError("Accept only a local report from this benchmark owner")
        report = load_report(source.read_text())
        (destination / "baseline.json").write_text(json.dumps(report, indent=2) + "\n")
        print("Accepted local codec benchmark baseline")
        return
    from tools.validation.codec import CODEC_BUILD_SETTINGS, driver_path, verify_build

    verify_build(root, os.environ.copy())
    starting_source = snapshot(root)
    golden = fixtures(root)
    driver = driver_path(root, os.environ.copy())
    cargo_version = subprocess.check_output(
        [str(root / "scripts/cargo-local.sh"), "--version"], text=True
    ).strip()
    compiler_environment = os.environ.copy()
    rustc = compiler_environment.get("RUSTC", "rustc")
    if (root / "local/cargo/bin/rustc").is_file():
        rustc = compiler_environment.get("RUSTC", str(root / "local/cargo/bin/rustc"))
        compiler_environment["RUSTUP_HOME"] = str(root / "local/rustup")
        compiler_environment["CARGO_HOME"] = str(root / "local/cargo")
    compiler_version = subprocess.check_output(
        [rustc, "-vV"], text=True, env=compiler_environment
    ).strip()
    identity_file = Path("/etc/machine-id")
    identity = platform.node().encode() + (
        identity_file.read_bytes() if identity_file.is_file() else b""
    )
    machine: JsonObject = {
        "machine_id_sha256": hashlib.sha256(identity).hexdigest(),
        "os": platform.platform(),
        "architecture": platform.machine(),
        "cpu": platform.processor(),
        "logical_cpus": os.cpu_count(),
        "python": sys.version,
        "cargo": cargo_version,
        "rustc": compiler_version,
        "build": "release",
        "build_environment": {key: os.environ.get(key) for key in CODEC_BUILD_SETTINGS},
        "toolchain_manifest": (root / "rust-toolchain.toml").read_text(),
        "workload": "full" if args.full else "smoke",
        "fixture_order": [fixture.file_type for fixture in golden],
        "measurement_protocol": 1,
        "methodology": {
            name: hashlib.sha256((root / name).read_bytes()).hexdigest()
            for name in (
                "crates/core/examples/pnm_codec.rs",
                "tools/validation/codec_benchmark.py",
            )
        },
        "fixtures": {fixture.file_type: fixture.sha256 for fixture in golden},
    }
    results: list[FixtureMeasurement] = []
    for api in BenchmarkAPI:
        for fixture in golden:
            capture = fixture.path.read_bytes()
            if api is BenchmarkAPI.RUST:
                result = api_measurement(
                    json_object(
                        subprocess.check_output(
                            [
                                str(driver),
                                "benchmark-full" if args.full else "benchmark-smoke",
                            ],
                            input=capture,
                        ).decode()
                    )
                )
            else:
                result = python_benchmark(capture, args.full)
            series = result["rss_bytes"]
            results.append(
                FixtureMeasurement(
                    **result,
                    file_type=fixture.file_type,
                    fixture_sha256=fixture.sha256,
                    input_bytes=len(capture),
                    memory_finding=memory_finding(series),
                )
            )
    report = BenchmarkReport(
        schema_version=1,
        commit=git(root, "rev-parse", "HEAD").decode().strip(),
        source_sha256=starting_source,
        utc=datetime.now(timezone.utc).isoformat(),
        compatibility=compatible_identity(machine),
        machine=machine,
        results=results,
        comparison="unestablished",
    )
    baseline = destination / "baseline.json"
    prior = load_report(baseline.read_text()) if baseline.exists() else None
    report["comparison"] = compare(prior, report)
    if report["comparison"] == "regression":
        # Confirm with an independent sequential run; single-run noise cannot block a push.
        confirmation: list[FixtureMeasurement] = []
        for row in report["results"]:
            fixture = next(f for f in golden if f.file_type == row["file_type"])
            capture = fixture.path.read_bytes()
            measured = (
                api_measurement(
                    json_object(
                        subprocess.check_output(
                            [
                                str(driver),
                                "benchmark-full" if args.full else "benchmark-smoke",
                            ],
                            input=capture,
                        ).decode()
                    )
                )
                if row["api"] is BenchmarkAPI.RUST
                else python_benchmark(capture, args.full)
            )
            confirmation.append(
                FixtureMeasurement(
                    **measured,
                    file_type=fixture.file_type,
                    fixture_sha256=fixture.sha256,
                    input_bytes=len(capture),
                    memory_finding=memory_finding(measured["rss_bytes"]),
                )
            )
        report["results"] = confirmation
        report["comparison"] = compare(prior, report)
    if snapshot(root) != starting_source:
        raise RuntimeError(
            "Codec source changed during benchmark; refusing stale measurements"
        )
    # Detailed results are local only; stdout intentionally contains no host IDs or per-format timings.
    name = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ") + ".json"
    (destination / "reports" / name).write_text(json.dumps(report, indent=2) + "\n")
    with (destination / "history.jsonl").open("a") as stream:
        stream.write(json.dumps(report, separators=(",", ":")) + "\n")
    print(
        "Codec benchmark complete: 11 goldens, Rust then Python; comparison:",
        report["comparison"],
    )
    if report["comparison"] == "regression":
        raise RuntimeError(
            "Repeated gross codec regression against compatible accepted local baseline; inspect ignored reports"
        )


if __name__ == "__main__":
    main()
