from collections import Counter

for filename in ['inputMelodies.txt', 'inputMelodiesAugmented.txt']:
    with open(filename, 'r', encoding='utf-8') as f:
        text = f.read()
    melodies = [line.replace(' ', '') for line in text.splitlines()]
    lengths = sorted(len(m) for m in melodies)
    counts = Counter(''.join(melodies))
    total = sum(counts.values())
    print("---", filename, "---")
    print("melodies:", len(melodies), "| unique:", len(set(melodies)))
    print("tokens (notes + rests):", total)
    print("vocabulary:", ''.join(sorted(counts)), "| size:", len(counts))
    print("melody length: min", lengths[0], "median", lengths[len(lengths)//2], "max", lengths[-1])
    print("token share (%):", {t: round(100*c/total, 1) for t, c in counts.most_common()})
    print("first melody:", melodies[0][:60])
    print()