"""Sur le PC : ajoute des vidéos au plan en ligne.
  python -P ajouter.py nouvelles.json
nouvelles.json : même format que plan.json (date, heure, video, dossier, description, lieu). Les fichiers sont pris dans le
dossier des rendus Revio, convertis, envoyés dans la release « medias », puis le plan est poussé."""
import json, os, subprocess, sys
import preparer_video as pv
nouvelles = json.load(open(sys.argv[1], encoding="utf-8"))
for it in nouvelles:
    it.setdefault("instagram", "à programmer"); it.setdefault("facebook", "à programmer")
    subprocess.run(["gh", "release", "upload", "medias", pv.video(it), "-R", "rickknd1/publication-revio", "--clobber"], check=True)
subprocess.run(["git", "pull", "-q", "--rebase"], check=True)
plan = json.load(open("plan.json", encoding="utf-8"))
cle = lambda x: (x["date"], x["heure"], x["video"])
deja = {cle(x) for x in plan}
plan = sorted(plan + [x for x in nouvelles if cle(x) not in deja], key=cle)
json.dump(plan, open("plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
subprocess.run(["git", "add", "plan.json"], check=True)
subprocess.run(["git", "commit", "-q", "-m", f"Plan : {len(nouvelles)} vidéos ajoutées"], check=True)
subprocess.run(["git", "push", "-q"], check=True)
print(len(plan), "Reels au plan")
