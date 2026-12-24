"""Commentaire « CARTE » sous une publication Revio : message privé avec le lien, puis courte réponse publique.
Le dépôt est public : aucun pseudo ni texte de commentaire n'est affiché ou enregistré, seulement l'identifiant du commentaire.
  python repondre.py [--essai]     (--essai : compte sans rien envoyer)
"""
import datetime as dt, json, random, re, sys, time, unicodedata
from meta import B, IG, PAGE, appel

LIEN = "https://fidelite.eoweb.site/creer-un-compte"
TUTO = "https://fidelite.eoweb.site/tuto"
MESSAGE = ("Bonjour et merci pour ton commentaire ! 👋\n\n"
           "Voici le lien pour créer la carte de fidélité de ton commerce, gratuitement :\n" + LIEN + "\n\n"
           "Et le tuto vidéo pour la créer pas à pas :\n" + TUTO + "\n\n"
           "Créer la carte prend deux minutes. Tes clients l'ajoutent dans leur téléphone en scannant un QR code, sans appli à installer.\n\n"
           "Une question ? Réponds simplement à ce message. L'équipe Revio")
REPONSES = ["C'est envoyé en DM 📩", "Envoyé en DM 📩", "Regarde tes DM 📩", "Le lien est dans tes DM 📩"]
essai = "--essai" in sys.argv
norm = lambda t: "".join(c for c in unicodedata.normalize("NFD", (t or "").lower()) if unicodedata.category(c) != "Mn")
etat = json.load(open("dm_etat.json", encoding="utf-8"))
deja, faits, echecs = set(etat["traites"]), 0, 0
moi = appel("GET", f"{B}/{IG}", {"fields": "username"})["username"]
limite = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=6)
for m in appel("GET", f"{B}/{IG}/media", {"fields": "id,comments_count", "limit": "50"}).get("data", []):
    if not m.get("comments_count"):
        continue
    for c in appel("GET", f"{B}/{m['id']}/comments", {"fields": "id,text,timestamp,username", "limit": "100"}).get("data", []):
        quand = dt.datetime.strptime(c["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        if c["id"] in deja or quand < limite or c.get("username") == moi or faits >= 25 or not re.search(r"\bcartes?\b", norm(c.get("text"))):
            continue
        faits += 1
        if essai:
            continue
        etat["traites"].append(c["id"])
        json.dump(etat, open("dm_etat.json", "w", encoding="utf-8"), indent=1)
        try:
            appel("POST", f"{B}/{PAGE}/messages", {"recipient": json.dumps({"comment_id": c["id"]}), "message": json.dumps({"text": MESSAGE})})
            appel("POST", f"{B}/{c['id']}/replies", {"message": random.choice(REPONSES)})
        except Exception as e:
            echecs += 1; print("ÉCHEC message ou réponse :", e)
        time.sleep(random.uniform(4, 10))
print(faits, "commentaire(s) CARTE,", echecs, "échec(s)")
