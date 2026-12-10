#!/usr/bin/env python3
"""Fait écouter un fichier audio par Gemini et affiche son retour (en français).

Claude ne peut pas écouter l'audio : Gemini le peut. Ce script lui envoie le fichier
avec le script prévu et une grille d'écoute, puis affiche sa réponse.

Usage :
  python3 ecoute_gemini.py final/avraham-et-les-statues-v3.mp3
  python3 ecoute_gemini.py final/x.mp3 --script transcriptions/script_conte.txt
  python3 ecoute_gemini.py final/x.mp3 --question "Le fracas couvre-t-il la voix ?"
  python3 ecoute_gemini.py a.mp3 --compare b.mp3   (laquelle sonne le plus naturel ?)
  python3 ecoute_gemini.py p1.mp3 p2.mp3 p3.mp3 --question "Classe ces prises…"
      (plusieurs fichiers : chacun est annoncé par son nom, pour choisir une prise)

La clé Gemini n'est jamais dans ce fichier ni dans une variable : elle est enregistrée
dans les réglages de l'environnement Claude Code et ajoutée aux requêtes par le proxy.
Coût : environ 25 jetons par seconde d'audio, moins d'un centime par conte.
"""
import argparse
import base64
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
# Modèles essayés dans l'ordre si l'un est saturé (503) ou hors quota (429).
# Tous gratuits ; « gemini-pro-latest » (plus fin) demande d'activer la facturation.
MODELS = ["gemini-flash-latest", "gemini-3.5-flash", "gemini-2.5-flash"]

GRILLE = """Tu es ingénieur du son et directeur artistique pour des contes audio pour enfants
en hébreu. Écoute attentivement tout le fichier, du début à la fin. Sois exigeant et honnête :
ne complimente pas par politesse, signale tout ce qui sonne faux. Réponds en français.

1. Déroulé : pour chaque phrase, donne le minutage de début (m:ss), qui parle
   (narrateur, Avraham, Terah) et le texte hébreu entendu. Note aussi chaque bruitage
   (minutage et ce que tu entends).
2. Problèmes, chacun avec son minutage :
   - mot hébreu mal prononcé ou sauté (compare au script fourni) ;
   - intonation peu naturelle, robotique, monotone, ou au contraire surjouée ;
   - coupure brusque, pause trop longue ou trop courte ;
   - bruitage qui couvre la voix, ou placé à un moment illogique dans l'histoire ;
   - musique trop forte ou qui « pompe » ; voix nettement plus forte ou plus faible que les autres.
3. Note de naturel sur 5 pour : narrateur, Avraham, Terah, bruitages, musique, mix global,
   avec une phrase de justification chacune.
4. Les 3 corrections les plus importantes, dans l'ordre, formulées concrètement.
"""


def compress(path):
    """MP3 mono 96 kbps : plus léger à envoyer, suffisant pour l'écoute."""
    out = Path(tempfile.mkdtemp()) / (Path(path).stem + ".mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-ac", "1", "-ar", "44100",
                    "-b:a", "96k", str(out)], check=True)
    return out


def audio_part(path):
    data = base64.b64encode(compress(path).read_bytes()).decode()
    return {"type": "input_audio", "input_audio": {"data": data, "format": "mp3"}}


class Busy(Exception):
    pass


def ask(parts, model):
    body = {"model": model, "messages": [{"role": "user", "content": parts}], "temperature": 0.2}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump(body, f)
    r = subprocess.run(["curl", "-sS", "--fail-with-body", "-X", "POST", ENDPOINT,
                        "-H", "Content-Type: application/json",
                        "-H", "Authorization: Bearer proxy-injected",  # remplacé par le proxy
                        "--data-binary", f"@{f.name}"], capture_output=True, text=True)
    Path(f.name).unlink()
    try:
        resp = json.loads(r.stdout)
    except json.JSONDecodeError:
        sys.exit(f"Réponse illisible de Gemini : {r.stdout[:500]} {r.stderr[:500]}")
    err = resp[0].get("error") if isinstance(resp, list) and resp else resp.get("error")
    if err or r.returncode:
        if err and err.get("code") in (429, 503):
            raise Busy(f"{model} : {err.get('code')} {err.get('message', '')[:120]}")
        sys.exit(f"Erreur Gemini : {json.dumps(resp, ensure_ascii=False)[:800]}")
    usage = resp.get("usage", {})
    return resp["choices"][0]["message"]["content"], usage


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audio", nargs="+", help="un fichier, ou plusieurs prises à comparer (avec --question)")
    ap.add_argument("--script", default=str(HERE / "transcriptions" / "script_conte.txt"),
                    help="texte prévu, pour vérifier la prononciation")
    ap.add_argument("--question", help="question précise à la place de la grille complète")
    ap.add_argument("--compare", help="second fichier : Gemini dit lequel sonne le plus naturel")
    ap.add_argument("--model", help=f"un modèle précis (par défaut : {', '.join(MODELS)})")
    ap.add_argument("--out", help="enregistre la réponse dans ce fichier")
    a = ap.parse_args()

    script = Path(a.script).read_text(encoding="utf-8") if Path(a.script).exists() else ""
    ref = f"\n\nScript prévu (avec les bruitages entre crochets) :\n{script}" if script else ""

    if len(a.audio) > 1:
        if not a.question:
            sys.exit("Avec plusieurs fichiers, précise --question (ce qu'il faut comparer).")
        parts = [{"type": "text", "text": GRILLE.split("1.")[0] + a.question + ref}]
        for i, f in enumerate(a.audio, 1):
            parts += [{"type": "text", "text": f"Prise {i} : « {Path(f).stem} »"}, audio_part(f)]
    elif a.compare:
        consigne = (GRILLE.split("1.")[0] + "Voici deux versions du même conte (A puis B). "
                    "Écoute les deux en entier. Laquelle sonne la plus naturelle et pourquoi ? "
                    "Compare narrateur, personnages, bruitages, musique et mix, avec des minutages. "
                    "Termine par ton choix (A ou B) et ce qu'il faudrait prendre de l'autre.")
        parts = [{"type": "text", "text": consigne + ref + "\n\nVersion A :"}, audio_part(a.audio[0]),
                 {"type": "text", "text": "Version B :"}, audio_part(a.compare)]
    else:
        consigne = (GRILLE.split("1.")[0] + a.question) if a.question else GRILLE
        parts = [{"type": "text", "text": consigne + ref}, audio_part(a.audio[0])]

    for model in ([a.model] if a.model else MODELS):
        try:
            text, usage = ask(parts, model)
            break
        except Busy as e:
            print(f"(indisponible, j'essaie le suivant) {e}", file=sys.stderr)
    else:
        sys.exit("Tous les modèles Gemini sont saturés ou hors quota : réessayer plus tard.")
    print(text)
    print(f"\n[{model} · jetons : {usage.get('prompt_tokens', '?')} en entrée, "
          f"{usage.get('completion_tokens', '?')} en sortie]")
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
