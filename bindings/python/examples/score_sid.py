# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
"""Score a fresh revision 2 generator directory with the installed native wheel."""
import argparse
import json
from pathlib import Path
from statistics import mean

from raven_pnm import SpectrumAnalysis
from raven_pnm.sid import Context, analyze_evidence

LABELS = ('irregular_wave', 'excess_band', 'floor_rise', 'product', 'low_pass',
          'high_pass', 'band_pass', 'band_stop', 'level_mismatch')


def evaluate(path: Path, automatic: bool) -> dict:
    """Compare each label once per capture on unions of inclusive original bins."""
    plan = json.loads(path.with_suffix('.truth.json').read_text(encoding='utf-8'))
    capture = SpectrumAnalysis.from_file(path)
    reference = None
    context = Context()
    if not automatic:
        context = Context(carriers_hz=tuple(plan['carriers_hz']), expected_step_db=plan['expected_step_db'])
        if plan['reference']:
            if plan['reference'] != 'clean.bin':
                raise ValueError('Unexpected reference')
            reference = SpectrumAnalysis.from_file(path.parent / 'clean.bin')
    report = analyze_evidence(capture, reference=reference, context=context)
    repeat = analyze_evidence(capture, reference=reference, context=context)
    if report.to_json() != repeat.to_json() or capture.to_codec().to_bytes() != path.read_bytes():
        raise ValueError(f'Unstable analysis or codec for {path}')
    covered = {k for f in report.findings for r in f.ranges for k in range(r.first_bin, r.last_bin + 1)}
    if len(covered) != report.unique_affected_bins or any(k >= plan['bin_count'] for k in covered):
        raise ValueError(f'Invalid original membership for {path}')
    case = {'name': path.stem, 'control': not plan['injections'], 'findings': len(report.findings),
            'new': sum(f.shape in LABELS for f in report.findings), 'unique': len(covered), 'labels': {}}
    for label in LABELS:
        truth = [i for i in plan['injections'] if i['observable'] == label]
        matches = [f for f in report.findings if f.shape == label]
        expected = {k for i in truth for k in range(i['first_bin'], i['last_bin'] + 1)}
        found = {k for f in matches for r in f.ranges for k in range(r.first_bin, r.last_bin + 1)}
        common = expected & found
        record = {'tp': int(bool(common)), 'fp': int(bool(found and not common)),
                  'fn': int(bool(expected and not common)), 'negative': int(not expected),
                  'false_alarm': int(bool(found and not expected))}
        if common:
            spacing = plan['spacing_hz']
            record['iou'] = len(common) / len(expected | found)
            record['center_hz'] = abs(mean(expected) - mean(found)) * spacing
            record['width_hz'] = abs(len(expected) - len(found)) * spacing
            errors = []
            for item in truth:
                if item['change_db'] is None:
                    continue
                target = item['change_db'] - (plan['expected_step_db'] or 0)
                for finding in matches:
                    if any(r.first_bin <= item['last_bin'] and r.last_bin >= item['first_bin']
                           for r in finding.ranges):
                        errors.append(abs(finding.change_db - target))
            if errors:
                record['db'] = mean(errors)
        case['labels'][label] = record
    return case


def summarize(cases: list[dict]) -> dict:
    """Return capture counts, class rates and mean matched-case localization errors."""
    controls = [c for c in cases if c['control']]
    result = {'controls': len(controls), 'any_alarm': sum(bool(c['findings']) for c in controls),
              'new_alarm': sum(bool(c['new']) for c in controls), 'classes': {}, 'cases': cases}
    for label in LABELS:
        records = [case['labels'][label] for case in cases]
        tp, fp, fn, negatives, alarms = (sum(r[key] for r in records)
                                         for key in ('tp', 'fp', 'fn', 'negative', 'false_alarm'))
        row = {'tp': tp, 'fp': fp, 'fn': fn, 'precision': tp / (tp + fp) if tp + fp else None,
               'recall': tp / (tp + fn) if tp + fn else None, 'fpr': alarms / negatives if negatives else None}
        for key in ('iou', 'center_hz', 'width_hz', 'db'):
            values = [r[key] for r in records if key in r]
            row[key] = mean(values) if values else None
        result['classes'][label] = row
    return result


def main() -> None:
    """Print machine-readable contextual and exploratory scores without pooling splits."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    root = parser.parse_args().directory
    scores = {}
    for split, expected in (('dev', 24), ('held', 24), ('measured', 6)):
        files = sorted((root / split).glob('*.bin'))
        if len(files) != expected:
            parser.error(f'Expected {expected} files in {split}')
        for mode in ('context', 'automatic'):
            scores[f'{split}-{mode}'] = summarize([evaluate(p, mode == 'automatic') for p in files])
    print(json.dumps(scores, allow_nan=False))


if __name__ == '__main__':
    main()
