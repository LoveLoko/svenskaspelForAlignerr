import os
import time
import datetime
from collections import defaultdict

def read_file(filename):
    with open(filename, 'r') as f:
        return [line.strip().split(',') for line in f if line.strip()]

def find_diff_index(a, b):
    diffs = [(i, a[i], b[i]) for i in range(len(a)) if a[i] != b[i]]
    return diffs if len(diffs) == 1 else None

def combine_strings(a, b, diff_index):
    i, val1, val2 = diff_index[0]
    combined = a.copy()
    values = set()

    for val in [a[i], b[i]]:
        if val.startswith("("):
            values.update(val.strip("()").split(","))
        else:
            values.add(val)

    combined[i] = f"({','.join(sorted(values))})"
    return combined

def merge_once(ids_to_lines, merge_counter, active_ids):
    new_lines = {}
    used_ids = set()
    merged_ids = []

    ids = list(active_ids)
    for i in range(len(ids)):
        if ids[i] in used_ids:
            continue
        for j in range(i+1, len(ids)):
            if ids[j] in used_ids:
                continue
            line1 = ids_to_lines[ids[i]]
            line2 = ids_to_lines[ids[j]]
            diff = find_diff_index(line1, line2)
            if diff:
                combined = combine_strings(line1, line2, diff)
                new_id = max(ids_to_lines.keys()) + 1
                ids_to_lines[new_id] = combined
                merge_counter[new_id] = merge_counter[ids[i]] + merge_counter[ids[j]] + 1
                used_ids.update([ids[i], ids[j]])
                merged_ids.append(new_id)
                break

    # Remove used (merged) ones from active
    active_ids.difference_update(used_ids)
    # Add new merged lines to active
    active_ids.update(merged_ids)

    return len(merged_ids) > 0  # True if new merges happened

def recursive_merge(original_lines):
    ids_to_lines = {i: line for i, line in enumerate(original_lines)}
    merge_counter = defaultdict(int)
    active_ids = set(ids_to_lines.keys())
    ever_merged_ids = set()

    round_num = 1
    while True:
        print(f"🔁 Merge Round {round_num}")
        previous_active = active_ids.copy()
        merged = merge_once(ids_to_lines, merge_counter, active_ids)
        if not merged:
            break
        ever_merged_ids.update(previous_active - active_ids)
        round_num += 1

    # Final IDs are those still in active_ids (final merged or unmerged)
    final_ids = list(active_ids)

    # Separate final merged and unmerged lines
    merged_lines = [(i, ids_to_lines[i], merge_counter[i]) for i in final_ids if merge_counter[i] > 0]
    unmerged_lines = [(i, ids_to_lines[i], 0) for i in final_ids if merge_counter[i] == 0]

    return merged_lines, unmerged_lines

def write_output(merged_lines, unmerged_lines, input_filename):
    base, ext = os.path.splitext(input_filename)
    output_filename = f"{base}_treated{ext}"

    # Sort merged lines by merge depth descending
    merged_lines.sort(key=lambda x: -x[2])

    with open(output_filename, 'w') as f:
        for _, line, _ in merged_lines + unmerged_lines:
            f.write(','.join(line) + '\n')

    return output_filename, len(merged_lines)


# === MAIN SCRIPT ===
# === File location ===
current_year = datetime.datetime.now().year
week_number = datetime.datetime.now().isocalendar()[1]
output_dir = fr"C:\myRepo\svenskaspelForAlignerr\data\{current_year}\Week{week_number}"
input_file = os.path.join(output_dir, "All_combinations.txt")


original_data = read_file(input_file)
merged, unmerged = recursive_merge(original_data)
output_file, merged_count = write_output(merged, unmerged, input_file)

print(f"\n✅ Output written to: {output_file}")
print(f"🧮 Total final merged lines: {merged_count}")
print(f"🧮 Unmerged lines kept: {len(unmerged)}")
