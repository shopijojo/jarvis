#!/usr/bin/env python3
"""Compare ce que Scribe a entendu avec le texte prévu, mot par mot.

Usage : python3 verif_transcription.py prevu.txt entendu.json
  prevu.txt   : le texte du script (avec ou sans voyelles, les [tags] sont ignorés)
  entendu.json : les mots renvoyés par Scribe ({"words": [{"text", "start", "end"}, ...]})

Signale les mots manquants, ajoutés ou différents, et les mots anormalement longs
(signe d'un mot étiré ou mal articulé). L'orthographe hébraïque varie (כל / כול) :
deux mots proches à 75 % ou plus sont considérés comme identiques.
"""
import difflib
import json
import re
import sys
import unicodedata


FINALES = str.maketrans("ךםןףץ", "כמנפצ")  # lettres finales → forme normale


def bare(text):
    """Mot sans voyelles ni ponctuation, lettres finales normalisées."""
    t = "".join(ch for ch in unicodedata.normalize("NFD", text)
                if not ("֑" <= ch <= "ׇ"))
    return re.sub(r"[^א-תa-zA-Z0-9]", "", t).translate(FINALES)


def words_of(text):
    """Mots du script : (forme comparée, forme écrite), sans les [tags]."""
    text = re.sub(r"\[[^\]]*\]", " ", text)
    return [(bare(x), x) for x in text.split() if bare(x)]


def same(a, b):
    return a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75


def main():
    exp_pairs = words_of(open(sys.argv[1], encoding="utf-8").read())
    expected = [b for b, _ in exp_pairs]
    data = json.load(open(sys.argv[2], encoding="utf-8"))
    data = data["words"] if isinstance(data, dict) else data
    heard_raw = [w for w in data
                 if w.get("type", "word") == "word" and not w["text"].startswith("[")]
    heard = [bare(w["text"]) for w in heard_raw]
    keep = [i for i, w in enumerate(heard) if w]
    heard, heard_raw = [heard[i] for i in keep], [heard_raw[i] for i in keep]

    sm = difflib.SequenceMatcher(None, expected, heard, autojunk=False)
    problems, wrong = [], 0
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            continue
        exp, got = expected[a0:a1], heard[b0:b1]
        if op == "replace" and len(exp) == len(got) and all(same(x, y) for x, y in zip(exp, got)):
            continue
        wrong += max(len(exp), len(got))
        t = heard_raw[b0]["start"] if b0 < len(heard_raw) else heard_raw[-1]["end"]
        said = " ".join(o for _, o in exp_pairs[a0:a1]) or "(rien)"
        heard_txt = " ".join(w["text"] for w in heard_raw[b0:b1]) or "(rien)"
        problems.append(f"  {t:6.2f} s  prévu « {said} »  entendu « {heard_txt} »")

    long_words = [f"  {w['start']:6.2f} s  « {w['text']} » dure {w['end'] - w['start']:.2f} s"
                  for w in heard_raw if w["end"] - w["start"] > 1.2]

    score = max(0.0, 1 - wrong / max(1, len(expected)))
    print(f"Mots prévus : {len(expected)}, entendus : {len(heard)}, conformes : {score:.0%}")
    print("Écarts :" if problems else "Écarts : aucun")
    print("\n".join(problems))
    if long_words:
        print("Mots anormalement longs :")
        print("\n".join(long_words))


if __name__ == "__main__":
    main()
