#!/usr/bin/env python3
"""Fetch historical ADS-B traces for State Farm aircraft from adsblol/globe_history."""
import os, sys, gzip, json, subprocess, shutil
from datetime import datetime, timedelta

AIRCRAFT = {
    'a1e03e': 'N22SF',
    'a5225b': 'N43SF',
    'a549da': 'N44SF',
    'aa40c5': 'N76SF',
}

REPOS = {
    2023: 'adsblol/globe_history_2023',
    2024: 'adsblol/globe_history_2024',
    2025: 'adsblol/globe_history_2025',
    2026: 'adsblol/globe_history_2026',
}

OUTPUT_DIR = os.environ.get('OUTPUT_DIR', 'historical_traces')

def fetch_day(date_obj):
    date_str = date_obj.strftime('%Y.%m.%d')
    year = date_obj.year
    repo = REPOS.get(year)
    if not repo:
        return date_str, []

    found = []
    extract_dir = f'/tmp/extract_{date_str.replace(".","")}'

    for instance in ['prod-0', 'staging-0']:
        tag = f"v{date_str}-planes-readsb-{instance}"
        base_url = f"https://github.com/{repo}/releases/download/{tag}/{tag}.tar"
        aa_file = f"/tmp/{tag}.aa"
        ab_file = f"/tmp/{tag}.ab"

        try:
            # Download both parts in parallel
            subprocess.run(['curl', '-sL', '--fail', '-o', aa_file, base_url + '.aa'],
                           check=True, timeout=300)
            # .ab might not exist for all releases
            ab_result = subprocess.run(['curl', '-sL', '--fail', '-o', ab_file, base_url + '.ab'],
                                       timeout=300, capture_output=True)
            has_ab = ab_result.returncode == 0 and os.path.exists(ab_file) and os.path.getsize(ab_file) > 0

            os.makedirs(extract_dir, exist_ok=True)

            patterns = []
            for hex_code in AIRCRAFT:
                last2 = hex_code[-2:]
                patterns.append(f'traces/{last2}/trace_full_{hex_code}.json')

            if has_ab:
                cmd = f'cat "{aa_file}" "{ab_file}" | tar -xf - -C "{extract_dir}" --wildcards ' + ' '.join(f'"{p}"' for p in patterns)
            else:
                cmd = f'tar -xf "{aa_file}" -C "{extract_dir}" --wildcards ' + ' '.join(f'"{p}"' for p in patterns)

            subprocess.run(cmd, shell=True, capture_output=True, timeout=120)

            for hex_code, tail in AIRCRAFT.items():
                last2 = hex_code[-2:]
                trace_path = os.path.join(extract_dir, 'traces', last2, f'trace_full_{hex_code}.json')
                if os.path.exists(trace_path):
                    with gzip.open(trace_path, 'rb') as gz:
                        data = gz.read()
                    json_data = json.loads(data)

                    day_dir = os.path.join(OUTPUT_DIR, date_obj.strftime('%Y-%m-%d'))
                    os.makedirs(day_dir, exist_ok=True)
                    out_file = os.path.join(day_dir, f'{tail}_{hex_code}.json')
                    with open(out_file, 'w') as f:
                        json.dump(json_data, f, indent=2)
                    found.append(tail)

            # Cleanup
            os.remove(aa_file)
            if os.path.exists(ab_file):
                os.remove(ab_file)
            shutil.rmtree(extract_dir, ignore_errors=True)

            if found:
                break

        except Exception as e:
            for f in [aa_file, ab_file]:
                if os.path.exists(f):
                    os.remove(f)
            shutil.rmtree(extract_dir, ignore_errors=True)
            continue

    return date_str, found

if __name__ == '__main__':
    start = datetime.strptime(os.environ.get('START', '2025-07-11'), '%Y-%m-%d')
    end = datetime.strptime(os.environ.get('END', '2025-07-13'), '%Y-%m-%d')

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    dates = []
    current = start
    while current <= end:
        dates.append(current)
        current += timedelta(days=1)

    print(f"Processing {len(dates)} days: {start.date()} to {end.date()}")

    total_found = 0
    for date_obj in dates:
        date_str, found = fetch_day(date_obj)
        if found:
            print(f"  {date_str}: Found {len(found)} traces ({', '.join(found)})")
            total_found += len(found)
        else:
            print(f"  {date_str}: No traces found")

    print(f"\nTotal: {total_found} trace files extracted")

    for root, dirs, files in os.walk(OUTPUT_DIR):
        for f in files:
            path = os.path.join(root, f)
            size = os.path.getsize(path)
            print(f"  {path} ({size} bytes)")
