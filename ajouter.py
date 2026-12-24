"""Sur le PC : ajoute des vidéos au plan en ligne.
  python ajouter.py nouvelles.json
nouvelles.json : même format que plan.json (date, heure, video, dossier, description, lieu). Les fichiers sont pris dans le
dossier des rendus Revio, convertis, envoyés dans la release « medias », puis le plan est poussé."""
import json, os, subprocess, sys, time
import preparer_video as pv
DEPOT = "rickknd1/publication-revio"


def envoyer(f, essais=6):
    """Connexion instable : on réessaie, et on ne renvoie pas un fichier déjà en ligne avec la même taille."""
    for k in range(essais):
        r = subprocess.run(["gh", "release", "view", "medias", "-R", DEPOT, "--json", "assets"], capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0 and any(a["name"] == os.path.basename(f) and a["size"] == os.path.getsize(f) and a["state"] == "uploaded" for a in json.loads(r.stdout)["assets"]):
            return print("en ligne :", os.path.basename(f), flush=True)
        subprocess.run(["gh", "release", "upload", "medias", f, "-R", DEPOT, "--clobber"])
        time.sleep(3 * k)
    raise SystemExit(f"Envoi impossible : {f}")


nouvelles = json.load(open(sys.argv[1], encoding="utf-8"))
for it in nouvelles:
    it.setdefault("instagram", "à programmer"); it.setdefault("facebook", "à programmer")
    envoyer(pv.video(it))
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
