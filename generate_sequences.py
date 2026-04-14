import random
import csv
from collections import Counter

random.seed(42)

# Pre-gap structure: (pre_c ones in first pre_len positions, rest post)
# Total tokens = 13, total ones (Correct=1) = 8
STRUCTURES = {
    'gap_3_correct':   {'pre_c': 3, 'pre_len': 3, 'post_c': 5, 'post_len': 10, 'pause': '400', 'tap': 'Token4'},
    'gap_3_incorrect': {'pre_c': 0, 'pre_len': 3, 'post_c': 8, 'post_len': 10, 'pause': '400', 'tap': 'Token4'},
    'gap_6_correct':   {'pre_c': 4, 'pre_len': 6, 'post_c': 4, 'post_len': 7,  'pause': '400', 'tap': 'Token7'},
    'gap_6_incorrect': {'pre_c': 2, 'pre_len': 6, 'post_c': 6, 'post_len': 7,  'pause': '400', 'tap': 'Token7'},
    'gap_9_correct':   {'pre_c': 6, 'pre_len': 9, 'post_c': 2, 'post_len': 4,  'pause': '400', 'tap': 'Token10'},
    'gap_9_incorrect': {'pre_c': 4, 'pre_len': 9, 'post_c': 4, 'post_len': 4,  'pause': '400', 'tap': 'Token10'},
}

BLOCKS = 4
TRIALS_PER_BLOCK = 150   # 6*10*2 (gap+base) + 30 random
COND_PER_BLOCK = 10      # per condition per block (5 Correct=1, 5 Correct=0)
RANDOM_PER_BLOCK = 30    # 15 Correct=1, 15 Correct=0


def max_run(seq):
    if not seq:
        return 0
    count = max_r = 1
    for i in range(1, len(seq)):
        if seq[i] == seq[i - 1]:
            count += 1
            if count > max_r:
                max_r = count
        else:
            count = 1
    return max_r


def generate_gap_template(pre_c, pre_len, post_c, post_len, max_attempts=200000):
    for _ in range(max_attempts):
        pre = [1] * pre_c + [0] * (pre_len - pre_c)
        post = [1] * post_c + [0] * (post_len - post_c)
        random.shuffle(pre)
        random.shuffle(post)
        full = pre + post
        if max_run(full) <= 4:
            return tuple(full)
    raise RuntimeError(f"Could not generate sequence: pre_c={pre_c} pre_len={pre_len} post_c={post_c} post_len={post_len}")


def generate_random_template(max_attempts=200000):
    for _ in range(max_attempts):
        seq = [1] * 8 + [0] * 5
        random.shuffle(seq)
        if max_run(seq) <= 4:
            return tuple(seq)
    raise RuntimeError("Could not generate valid random sequence")


def flip(seq):
    return tuple(1 - x for x in seq)


# ── Build all rows ──────────────────────────────────────────────────────────
all_rows = []

for block in range(1, BLOCKS + 1):
    block_rows = []

    # 6 gap conditions × 10 trials each (+ 6 matched baselines × 10 each)
    for gap_cond, struct in STRUCTURES.items():
        base_cond = gap_cond.replace('gap_', 'base_')

        # Generate 5 distinct Correct=1 templates
        templates_c1 = []
        seen = set()
        while len(templates_c1) < 5:
            t = generate_gap_template(
                struct['pre_c'], struct['pre_len'],
                struct['post_c'], struct['post_len']
            )
            if t not in seen:
                seen.add(t)
                templates_c1.append(t)

        templates_c0 = [flip(t) for t in templates_c1]

        for tokens, correct in (
            [(t, 1) for t in templates_c1] + [(t, 0) for t in templates_c0]
        ):
            # Gap trial
            block_rows.append({
                'Subject': 1,
                'tokens': tokens,
                'pause_duration': struct['pause'],
                'token_after_pause': struct['tap'],
                'block': block,
                'Correct': correct,
                'Trial_cond': gap_cond,
            })
            # Matched baseline trial (identical tokens, different pause fields)
            block_rows.append({
                'Subject': 1,
                'tokens': tokens,
                'pause_duration': 'none',
                'token_after_pause': 'none',
                'block': block,
                'Correct': correct,
                'Trial_cond': base_cond,
            })

    # 30 random trials (15 Correct=1, 15 Correct=0)
    for correct in [1] * 15 + [0] * 15:
        t = generate_random_template()
        if correct == 0:
            t = flip(t)
        block_rows.append({
            'Subject': 1,
            'tokens': t,
            'pause_duration': 'none',
            'token_after_pause': 'none',
            'block': block,
            'Correct': correct,
            'Trial_cond': 'random',
        })

    random.shuffle(block_rows)
    all_rows.extend(block_rows)


# ── Assign trial numbers ────────────────────────────────────────────────────
FIELDNAMES = (
    ['trial', 'Subject']
    + [f'Token{i}' for i in range(1, 14)]
    + ['pause_duration', 'token_after_pause', 'block', 'Correct', 'Trial_cond']
)

output_rows = []
for trial_num, row in enumerate(all_rows, start=1):
    out = {'trial': trial_num, 'Subject': row['Subject']}
    for i, val in enumerate(row['tokens'], start=1):
        out[f'Token{i}'] = val
    out['pause_duration'] = row['pause_duration']
    out['token_after_pause'] = row['token_after_pause']
    out['block'] = row['block']
    out['Correct'] = row['Correct']
    out['Trial_cond'] = row['Trial_cond']
    output_rows.append(out)


# ── Verification ────────────────────────────────────────────────────────────
def verify(rows):
    errors = []

    # 1. Total rows and blocks
    if len(rows) != 600:
        errors.append(f"[FAIL] Total rows = {len(rows)}, expected 600")
    else:
        print("[PASS] 1. Total rows = 600")

    block_counts = Counter(r['block'] for r in rows)
    if len(block_counts) != 4 or any(v != 150 for v in block_counts.values()):
        errors.append(f"[FAIL] Block counts: {dict(block_counts)}, expected 4×150")
    else:
        print("[PASS] 2. 4 blocks × 150 rows each")

    # 2. Structured conditions: 40 total, 10 per block
    structured = [c for c in STRUCTURES] + [c.replace('gap_','base_') for c in STRUCTURES]
    for cond in structured:
        cond_rows = [r for r in rows if r['Trial_cond'] == cond]
        if len(cond_rows) != 40:
            errors.append(f"[FAIL] {cond}: {len(cond_rows)} rows, expected 40")
        else:
            per_block = Counter(r['block'] for r in cond_rows)
            if any(v != 10 for v in per_block.values()):
                errors.append(f"[FAIL] {cond} per-block: {dict(per_block)}")
    if not any(cond in e for e in errors for cond in structured):
        print("[PASS] 3. Each structured condition: 40 rows, 10 per block")

    # 3. Random: 120 total, 30 per block
    rand_rows = [r for r in rows if r['Trial_cond'] == 'random']
    if len(rand_rows) != 120:
        errors.append(f"[FAIL] random rows = {len(rand_rows)}, expected 120")
    else:
        per_block = Counter(r['block'] for r in rand_rows)
        if any(v != 30 for v in per_block.values()):
            errors.append(f"[FAIL] random per-block: {dict(per_block)}")
        else:
            print("[PASS] 4. Random: 120 rows, 30 per block")

    # 4. Gap pause fields
    GAP_TAP = {'gap_3': 'Token4', 'gap_6': 'Token7', 'gap_9': 'Token10'}
    for cond in STRUCTURES:
        prefix = cond[:5]  # 'gap_3', 'gap_6', 'gap_9'
        for r in rows:
            if r['Trial_cond'] == cond:
                if r['pause_duration'] != '400':
                    errors.append(f"[FAIL] {cond} row {r['trial']}: pause={r['pause_duration']}")
                    break
                if r['token_after_pause'] != GAP_TAP[prefix]:
                    errors.append(f"[FAIL] {cond} row {r['trial']}: tap={r['token_after_pause']}")
                    break
    if not any('pause=' in e or 'tap=' in e for e in errors):
        print("[PASS] 5. Gap trials: pause_duration=400, correct token_after_pause")

    # 5. Baseline and random have none/none
    for cond in [c.replace('gap_','base_') for c in STRUCTURES] + ['random']:
        for r in rows:
            if r['Trial_cond'] == cond:
                if r['pause_duration'] != 'none' or r['token_after_pause'] != 'none':
                    errors.append(f"[FAIL] {cond} row {r['trial']}: pause/tap not none")
                    break
    if not any('not none' in e for e in errors):
        print("[PASS] 6. Baseline/random trials: pause_duration=none, token_after_pause=none")

    # 6. Pre-gap token counts
    PRE_STRUCTURE = {
        'gap_3_correct':   (3, 3),   # (pre_c, pre_len)
        'gap_3_incorrect': (0, 3),
        'gap_6_correct':   (4, 6),
        'gap_6_incorrect': (2, 6),
        'gap_9_correct':   (6, 9),
        'gap_9_incorrect': (4, 9),
    }
    pre_fail = False
    for cond, (exp_pre_c, pre_len) in PRE_STRUCTURE.items():
        for r in rows:
            if r['Trial_cond'] == cond:
                tokens = [r[f'Token{i}'] for i in range(1, 14)]
                correct = r['Correct']
                if correct == 1:
                    pre_ones = sum(tokens[:pre_len])
                    if pre_ones != exp_pre_c:
                        errors.append(f"[FAIL] {cond} Correct=1 row {r['trial']}: pre-gap ones={pre_ones}, expected {exp_pre_c}")
                        pre_fail = True
                        break
                else:  # Correct=0: ones are incorrect, zeros are correct
                    pre_zeros = sum(1 for x in tokens[:pre_len] if x == 0)
                    if pre_zeros != exp_pre_c:
                        errors.append(f"[FAIL] {cond} Correct=0 row {r['trial']}: pre-gap zeros={pre_zeros}, expected {exp_pre_c}")
                        pre_fail = True
                        break
    if not pre_fail:
        print("[PASS] 7. Pre-gap token counts match STRUCTURES table")

    # 7. Run constraint ≤ 4
    run_fail = False
    for r in rows:
        tokens = [r[f'Token{i}'] for i in range(1, 14)]
        mr = max_run(tokens)
        if mr > 4:
            errors.append(f"[FAIL] Row {r['trial']} ({r['Trial_cond']}): max run={mr}")
            run_fail = True
            break
    if not run_fail:
        print("[PASS] 8. Max consecutive run ≤ 4 for every trial")

    # 8. Matched baselines
    GAP_TO_BASE = {c: c.replace('gap_', 'base_') for c in STRUCTURES}
    match_fail = False
    for gap_cond, base_cond in GAP_TO_BASE.items():
        gap_keys = set(
            tuple([r[f'Token{i}'] for i in range(1, 14)] + [r['Correct'], r['block']])
            for r in rows if r['Trial_cond'] == gap_cond
        )
        base_keys = set(
            tuple([r[f'Token{i}'] for i in range(1, 14)] + [r['Correct'], r['block']])
            for r in rows if r['Trial_cond'] == base_cond
        )
        if gap_keys != base_keys:
            errors.append(f"[FAIL] Matched baseline mismatch: {gap_cond} vs {base_cond}")
            match_fail = True
    if not match_fail:
        print("[PASS] 9. Every gap trial has a token-identical baseline counterpart")

    # 9. 50/50 Correct split within each condition
    for cond in structured + ['random']:
        cond_rows = [r for r in rows if r['Trial_cond'] == cond]
        c1 = sum(1 for r in cond_rows if r['Correct'] == 1)
        c0 = len(cond_rows) - c1
        ratio = c1 / len(cond_rows) if cond_rows else 0
        if not (0.4 <= ratio <= 0.6):
            errors.append(f"[FAIL] {cond} Correct split: {c1}/{c0} (ratio={ratio:.2f})")
    if not any('split' in e for e in errors):
        print("[PASS] 10. Correct column is ~50/50 within each condition")

    # 10. 8 correct / 5 incorrect for every trial
    count_fail = False
    for r in rows:
        tokens = [r[f'Token{i}'] for i in range(1, 14)]
        correct = r['Correct']
        if correct == 1:
            n_correct = sum(tokens)
        else:
            n_correct = sum(1 for x in tokens if x == 0)
        if n_correct != 8:
            errors.append(f"[FAIL] Row {r['trial']} ({r['Trial_cond']}): n_correct={n_correct}, expected 8")
            count_fail = True
            break
    if not count_fail:
        print("[PASS] 11. Every trial has exactly 8 correct and 5 incorrect tokens")

    return errors


# Convert token values to int for verification
for r in output_rows:
    for i in range(1, 14):
        r[f'Token{i}'] = int(r[f'Token{i}'])
    r['Correct'] = int(r['Correct'])
    r['block'] = int(r['block'])

print("\n=== Verification Results ===")
errors = verify(output_rows)

if errors:
    print("\nFAILURES:")
    for e in errors:
        print(" ", e)
    raise SystemExit("CSV not written due to verification failures.")

# ── Write CSV ───────────────────────────────────────────────────────────────
out_path = '/Users/gabeli/Desktop/tokens_task/sequences_with_profiles.csv'
with open(out_path, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
    writer.writeheader()
    writer.writerows(output_rows)

print(f"\nWrote {len(output_rows)} rows to {out_path}")
