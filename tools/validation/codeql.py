#
# Copyright 2026 RAVEN contributors
# SPDX-License-Identifier: Apache-2.0
#
"""Verify GitHub's processed CodeQL analysis before publishing tag packages."""
import json
import os
import subprocess
import time


def verify_upload(repository: str, upload: str, ref: str, commit: str, category: str) -> None:
    """Require one successful, nonempty rule set for this exact language upload."""
    if not upload:
        raise ValueError('CodeQL returned no SARIF upload ID')
    command = ['gh', 'api', '--method', 'GET', f'repos/{repository}/code-scanning/analyses',
               '-f', f'sarif_id={upload}']
    for attempt in range(6):
        records = json.loads(subprocess.check_output(command, timeout=30))
        if records != []:
            break
        if attempt < 5:
            time.sleep(5)
    if not isinstance(records, list) or len(records) != 1:
        raise ValueError(f'Expected one processed analysis for {category} on {ref}')
    analysis = records[0]
    if not isinstance(analysis, dict):
        raise ValueError(f'Malformed analysis record for {category} on {ref}')
    expected = {'sarif_id': upload, 'ref': ref, 'commit_sha': commit}
    if any(analysis.get(key) != value for key, value in expected.items()):
        raise ValueError(f'CodeQL analysis identity differs from {category} on {ref} at {commit}')
    if analysis.get('category') not in (category, category + '/'):
        raise ValueError(f'Expected the {category} analysis on {ref}')
    rules = analysis.get('rules_count')
    if analysis.get('error') or analysis.get('warning') or type(rules) is not int or rules <= 0:
        raise ValueError(f"CodeQL {category} on {ref} ran {rules} rules: "
                         f"error={analysis.get('error')!r}, warning={analysis.get('warning')!r}")
    print(f'Verified {category} on {ref} at {commit}: {rules} rules')


if __name__ == '__main__':
    verify_upload(os.environ['GITHUB_REPOSITORY'], os.environ['SARIF_ID'], os.environ['GITHUB_REF'],
                  os.environ['GITHUB_SHA'], '/language:' + os.environ['SCAN_LANGUAGE'])
