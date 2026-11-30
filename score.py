import re                          # regular expressions, to read CIGAR strings
import sys                         # access to the command-line arguments
from collections import Counter    # a dictionary that counts, starting from 0

TOLERANCE = 10   # bases the reported start may be off and still count as correct

def records(path):
    """Yield one tuple per primary record in a SAM file."""
    with open(path) as f:
        for line in f:
            if line.startswith("@"):          # header line, not a read
                continue
            col = line.rstrip("\n").split("\t")
            flag = int(col[1])
            if flag & 0x900:                  # 256 secondary + 2048 supplementary
                continue
            mate = 1 if flag & 64 else 2      # 64 = first read of the pair
            tags = {t[:2] for t in col[11:]}  # names of optional tags, e.g. "Zs"
            yield col[0], mate, flag, col[2], int(col[3]), col[5], tags

def left_clip(cigar):
    """Bases soft-clipped at the start of the read (0 if none)."""
    m = re.match(r"(\d+)S", cigar)
    return int(m.group(1)) if m else 0

# 1. Load the truth: where each read came from and what it carries.
truth = {}
for name, mate, flag, chrom, pos, cigar, tags in records(sys.argv[1]):
    if "I" in cigar or "D" in cigar:
        kind = "indel"
    elif "Zs" in tags:
        kind = "snp"
    else:
        kind = "none"
    truth[(name, mate)] = (chrom, pos, kind)

# 2. Compare each aligned read with the truth.
total, aligned, correct, clipped = Counter(), Counter(), Counter(), Counter()
for name, mate, flag, chrom, pos, cigar, tags in records(sys.argv[2]):
    true_chrom, true_pos, kind = truth[(name, mate)]
    total[kind] += 1
    if flag & 4:                              # 4 = read did not align
        continue
    aligned[kind] += 1
    start = pos - left_clip(cigar)            # start as if nothing were clipped
    if chrom == true_chrom and abs(start - true_pos) <= TOLERANCE:
        correct[kind] += 1
    if "S" in cigar:
        clipped[kind] += 1

# 3. Print one row per read class.
print("class\treads\taligned%\tcorrect%\tclipped%")
for kind in ("none", "snp", "indel"):
    n = total[kind]
    if n:
        print(kind, n,
              f"{100 * aligned[kind] / n:.2f}",
              f"{100 * correct[kind] / n:.2f}",
              f"{100 * clipped[kind] / n:.2f}", sep="\t")
