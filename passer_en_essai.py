"""Passe les Reels restants en Reels d'essai Instagram, 10 par jour, sans changer les dates Facebook.
  python passer_en_essai.py 2027-01-01            montre le résultat sans rien écrire
  python passer_en_essai.py 2027-01-01 --ecrire   écrit plan.json (à pousser ensuite)
« ig_date » et « ig_heure » ne servent qu'à Instagram ; « date » et « heure » restent celles de Facebook."""
import collections, datetime as dt, json, sys
from replanifier import metier, style

HEURES = [f"{h:02d}:00" for h in range(9, 19)]


def refaire(plan, debut):
    reste = [x for x in plan if x["instagram"] == "à programmer" and x["date"] >= debut]
    jour, veille = dt.date.fromisoformat(debut), set()
    dessins = lambda L: sum(style(x) == "dessin" for x in L)
    while reste:
        # la part de dessins animés reste la même chaque jour, pour comparer les styles
        quota = {True: round(10 * dessins(reste) / len(reste))}; quota[False] = 10 - quota[True]
        pris, textes, dernier = set(), set(), None
        for h in HEURES:
            nb = collections.Counter(style(x) for x in reste)
            ok = [x for x in reste if metier(x) not in pris and x["description"] not in textes | veille]
            if not ok: break
            # le style le plus nombreux d'abord, sans deux fois de suite le même si possible
            x = min(ok, key=lambda x: (quota[style(x) == "dessin"] <= 0, style(x) == dernier, -nb[style(x)], x["date"], x["heure"]))
            x["ig_date"], x["ig_heure"], x["essai"] = jour.isoformat(), h, "oui"
            quota[style(x) == "dessin"] -= 1; reste.remove(x); pris.add(metier(x)); textes.add(x["description"]); dernier = style(x)
        veille = textes; jour += dt.timedelta(days=1)


if __name__ == "__main__":
    plan = json.load(open("plan.json", encoding="utf-8"))
    refaire(plan, sys.argv[1])
    for x in plan:  # le jour de l'essai : mêmes heures, format essai
        if x["instagram"] == "à programmer" and x["date"] < sys.argv[1]: x["essai"] = "oui"
    L = sorted((x for x in plan if x.get("ig_date")), key=lambda x: (x["ig_date"], x["ig_heure"]))
    assert len({(x["ig_date"], x["ig_heure"]) for x in L}) == len(L)
    for d in sorted({x["ig_date"] for x in L}):
        J = [x for x in L if x["ig_date"] == d]; m = [metier(x) for x in J]
        print(d, len(J), dict(collections.Counter(x["lieu"] for x in J)), dict(collections.Counter(style(x) for x in J)), "" if len(set(m)) == len(m) else "MÉTIER EN DOUBLE")
    print("total", len(L), "| en essai", sum(x["essai"] == "oui" for x in plan))
    if "--ecrire" in sys.argv: json.dump(plan, open("plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
