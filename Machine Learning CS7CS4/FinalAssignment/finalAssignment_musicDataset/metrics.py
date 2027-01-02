import math
import os
import random
from collections import Counter, defaultdict
os.chdir(os.path.dirname(os.path.abspath(__file__)))

NOTES = 'CcDdEFfGgAaB'
VOCAB = '\n' + NOTES + 'R'      
MAJOR = {0, 2, 4, 5, 7, 9, 11} 

def load(name):
    with open(f'melodies_{name}.txt', 'r', encoding='utf-8') as f:
        return f.read().splitlines()

# ----- prediction metrics: baselines -----
def ngram_baseline(train, test, context):
    """Predict the next token from the last `context` tokens. Returns loss and accuracy."""
    counts = defaultdict(Counter)
    for m in train:
        m = '\n' + m + '\n'
        for i in range(1, len(m)):
            counts[m[max(0, i - context):i]][m[i]] += 1
    loss, correct, total = 0, 0, 0
    for m in test:
        m = '\n' + m + '\n'
        for i in range(1, len(m)):
            c = counts[m[max(0, i - context):i]]
            loss -= math.log((c[m[i]] + 1) / (sum(c.values()) + len(VOCAB)))  # add-one smoothing
            correct += max(VOCAB, key=lambda t: c[t]) == m[i]
            total += 1
    return loss / total, correct / total

# ----- generation metrics -----
def intervals(melody):
    """Semitone steps between neighbouring notes (rests skipped), from -5 to +6."""
    p = [NOTES.index(t) for t in melody if t in NOTES]
    return [(b - a + 5) % 12 - 5 for a, b in zip(p, p[1:])]

def interval_distance(melodies, reference):
    """Jensen-Shannon divergence between interval distributions (0 = same, 1 = no overlap)."""
    p, q = (Counter(i for m in ms for i in intervals(m)) for ms in (melodies, reference))
    P, Q, total = sum(p.values()), sum(q.values()), 0
    for k in range(-5, 7):
        a, b = p[k] / P, q[k] / Q
        for x in (a, b):
            if x > 0:
                total += 0.5 * x * math.log2(x / ((a + b) / 2))
    return total

def in_key_share(melodies, window=32):
    """Average share of notes that fit the best single major/minor key, over 32-note windows."""
    shares = []
    for m in melodies:
        p = [NOTES.index(t) for t in m if t in NOTES]
        for s in range(0, len(p) - window + 1, window):
            w = p[s:s + window]
            shares.append(max(sum((n - k) % 12 in MAJOR for n in w) for k in range(12)) / window)
    return sum(shares) / len(shares)

def copy_rate(melodies, train, n=16):
    """Share of n-interval sequences that also appear in training, in any key."""
    seen = {tuple(iv[i:i + n]) for m in train for iv in [intervals(m)] for i in range(len(iv) - n + 1)}
    grams = [tuple(iv[i:i + n]) for m in melodies for iv in [intervals(m)] for i in range(len(iv) - n + 1)]
    return sum(g in seen for g in grams) / len(grams)

if __name__ == '__main__':
    train, val = load('train'), load('val')
    print(f"uniform: loss {math.log(len(VOCAB)):.4f}, accuracy {1 / len(VOCAB):.4f}")
    for context in [0, 1, 2, 3, 4, 5]:
        loss, acc = ngram_baseline(train, val, context)
        print(f"{context}-token context: loss {loss:.4f}, perplexity {math.exp(loss):.2f}, accuracy {acc:.4f}")

    originals = train[:292] 
    random.seed(1337)
    noise = [''.join(random.choices(VOCAB[1:], k=len(m))) for m in val]
    for name, ms in [('real (val songs)', val), ('random notes', noise)]:
        print(f"{name}: interval distance {interval_distance(ms, originals):.4f}, "
              f"in-key share {in_key_share(ms):.4f}, copy rate {copy_rate(ms, originals):.4f}")