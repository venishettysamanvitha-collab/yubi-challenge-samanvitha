"""A small Naive Bayes text classifier (standard library only)."""
import math
import re
from collections import Counter, defaultdict


def features(text):
    """Words and word pairs from a sentence."""
    words = re.findall(r"[a-z']+", text.lower())
    return words + [f"{a} {b}" for a, b in zip(words, words[1:])]


class NaiveBayes:
    def __init__(self, examples):
        self.counts = defaultdict(Counter)
        docs = Counter()
        for label, text in examples:
            docs[label] += 1
            self.counts[label].update(features(text))
        self.vocab = {f for c in self.counts.values() for f in c}
        self.priors = {k: math.log(n / sum(docs.values())) for k, n in docs.items()}
        self.totals = {k: sum(c.values()) for k, c in self.counts.items()}

    def predict(self, text):
        """Return (label, probability) for one sentence."""
        known = [f for f in features(text) if f in self.vocab]
        if not known:
            return "SAFE", 1.0
        scores = {}
        for label, prior in self.priors.items():
            size = self.totals[label] + len(self.vocab)
            scores[label] = prior + sum(
                math.log((self.counts[label][f] + 1) / size) for f in known)
        best = max(scores, key=scores.get)
        total = sum(math.exp(s - scores[best]) for s in scores.values())
        return best, 1 / total


def load_model(path="data/train.txt"):
    with open(path, encoding="utf-8") as f:
        return NaiveBayes([line.strip().split("|", 1) for line in f if line.strip()])