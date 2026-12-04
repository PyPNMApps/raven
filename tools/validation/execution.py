#!/usr/bin/env python3
#
# Copyright 2026 PNM Viewer contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Timed command execution and bounded, joined validation lanes."""
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_EXCEPTION
import json
import os
from pathlib import Path
import signal
import subprocess
import threading
import time

_ACTIVE = set()
_LOCK = threading.Lock()
_CANCELLED = threading.Event()


def _stop(process):
    """Stop an owned process group, including descendants, without elevation."""
    if os.name == 'posix':
        try:
            os.killpg(process.pid, signal.SIGTERM)
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                pass
            os.killpg(process.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    elif process.poll() is None:
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)


def _cargo_json(command):
    """Request Cargo artifact evidence while preserving test/compiler arguments."""
    command = list(map(str, command))
    if len(command) > 1 and Path(command[0]).name in ('cargo', 'cargo.exe', 'cargo-local.sh'):
        if command[1] in ('build', 'test', 'clippy'):
            position = len(command)
            if '--' in command:
                position = command.index('--')
            command.insert(position, '--message-format=json')
    return command


def run_stage(label, command, root, environment=None):
    """Run one stage with readable output, timing and Cargo artifact counts.

    label/command are trusted stage metadata; root is its checkout and environment
    an optional copied child environment. Never execute a shell string. Record
    JSON/log evidence beneath RAVEN_VALIDATION_LOG_DIR when configured. Compiler,
    test and cancellation failures propagate after owned children are stopped.
    """
    if _CANCELLED.is_set():
        raise RuntimeError('Validation lane cancelled')
    command = _cargo_json(command)
    started = time.monotonic()
    compiled_at = None
    rebuilt = fresh = 0
    active_environment = environment
    if active_environment is None:
        active_environment = os.environ
    log_root = active_environment.get('RAVEN_VALIDATION_LOG_DIR')
    stem = label.lower().replace(' ', '-').replace('/', '-')
    output = None
    if log_root:
        output = (Path(log_root) / (stem + '.log')).open('w', encoding='utf-8')
    print(f'[validation] Start: {label}', flush=True)
    process = None
    status = 1
    cargo_events = (len(command) > 1 and Path(command[0]).name in
                    ('cargo', 'cargo.exe', 'cargo-local.sh') and command[1] in ('build', 'test', 'clippy'))
    try:
        process = subprocess.Popen(command, cwd=root, env=environment, stdout=subprocess.PIPE,
                                   stderr=subprocess.STDOUT, text=True, encoding='utf-8',
                                   errors='replace', start_new_session=os.name == 'posix')
        with _LOCK:
            _ACTIVE.add(process)
            if _CANCELLED.is_set():
                _stop(process)
        for line in process.stdout:
            if output:
                output.write(line)
            event = None
            if cargo_events:
                try:
                    event = json.loads(line)
                except (ValueError, TypeError):
                    pass
            if isinstance(event, dict) and event.get('reason') == 'compiler-artifact':
                if event.get('fresh') is True:
                    fresh += 1
                else:
                    rebuilt += 1
            elif isinstance(event, dict) and event.get('reason') == 'compiler-message':
                print(event.get('message', {}).get('rendered', line), end='', flush=True)
            elif isinstance(event, dict) and event.get('reason') == 'build-script-executed':
                # Cargo also emits cached build-script metadata; keep it in the
                # raw log without claiming it proves a C++ rebuild or cache hit.
                pass
            elif isinstance(event, dict) and event.get('reason') == 'build-finished':
                compiled_at = time.monotonic()
            else:
                print(line, end='', flush=True)
        status = process.wait()
        if status:
            raise subprocess.CalledProcessError(status, command)
    finally:
        if process is not None:
            if status:
                _stop(process)
            process.stdout.close()
            with _LOCK:
                _ACTIVE.discard(process)
        if output:
            output.close()
        finished = time.monotonic()
        result = {'stage': label, 'seconds': round(finished - started, 3),
                  'rebuilt_units': rebuilt, 'fresh_units': fresh, 'exit_code': status}
        if compiled_at is not None:
            result['compile_seconds'] = round(compiled_at - started, 3)
            result['execution_seconds'] = round(finished - compiled_at, 3)
        if log_root:
            (Path(log_root) / (stem + '.json')).write_text(json.dumps(result, indent=2) + '\n')
        outcome = 'Failed'
        if status == 0:
            outcome = 'Passed'
        message = f'[validation] {outcome}: {label}: {result["seconds"]:.2f}s'
        if cargo_events:
            message += f'; {rebuilt} rebuilt / {fresh} cached Cargo units'
        print(message, flush=True)
    return result


def install_termination_handler():
    """Translate SIGTERM into normal unwinding so nested stages stop children.

    Install only from an executable's main thread, not during module import or
    test discovery. SIGINT keeps Python's existing KeyboardInterrupt behavior.
    """
    def interrupt(signum, frame):
        raise KeyboardInterrupt('Validation terminated')
    signal.signal(signal.SIGTERM, interrupt)


def parallel(first, second):
    """Run two independent lanes; stop and join all owned work on any failure.

    Callables must use run_stage for subprocesses. Preserve their exceptions and
    wait for both workers before returning. Never run competing Cargo lanes.
    """
    _CANCELLED.clear()
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(first), pool.submit(second)]
        try:
            done, _ = wait(futures, return_when=FIRST_EXCEPTION)
            for future in done:
                future.result()
            for future in futures:
                future.result()
        except BaseException:
            _CANCELLED.set()
            with _LOCK:
                processes = list(_ACTIVE)
            for process in processes:
                _stop(process)
            for future in futures:
                try:
                    future.result()
                except BaseException:
                    pass
            raise
        finally:
            _CANCELLED.clear()
