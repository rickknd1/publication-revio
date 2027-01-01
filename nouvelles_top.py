"""Versions jamais publiées des sujets à plus de 1 000 vues : une de plus à 12 h 30 et une à 15 h 30, Instagram seulement, en Reel d'essai."""
import json, re
R = "C:/Users/GIGABYTE/Downloads/FD_PROJET_FIDELITE/FD_PROJET_FIDELITE/FD/videos"
CTA = "Commente CARTE, on crée la tienne gratuitement."
C = [  # contours : vidéo, accroche, texte
("contours_3d_01__orange_bill", "Deux semaines, et ses contours sont déjà flous. Il va chez qui ?", "Tu es coiffeur à {v} ? Quand il tarde à revenir, ta carte de fidélité lui envoie un rappel sur son téléphone. Tu n'as pas à lui courir après."),
("contours_3d_02__vert_adam", "Si j'avais un salon, je ne laisserais pas un client oublier ses contours.", "Tu as un salon de coiffure à {v} ? Il scanne un QR code au comptoir, et ta carte est dans son téléphone. Un tampon par coupe, et la dixième peut être offerte."),
("contours_3d_03__rouge_adam", "Des contours, ça tient une semaine. Et ton client, tu le gardes combien de temps ?", "Tu es barbier à {v} ? Avec une carte à tampons dans son téléphone, il a une raison de revenir s'asseoir chez toi, même si le voisin est plus près."),
("contours_3d_01__vert_daniel", "Il est sorti de chez toi tout propre. Un mois après, c'est le voisin qui le coiffe.", "Tu tiens un salon à {v} ? Ta carte de fidélité reste dans le téléphone de ton client et lui rappelle de passer. Rien à installer pour lui."),
("contours_3d_02__orange_bella", "Ton client ramène son ami. Et toi, tu le remercies comment ?", "Tu es coiffeur à {v} ? Chaque client peut partager ta carte de fidélité sur WhatsApp. Quand son ami vient, ils gagnent un bonus tous les deux."),
("contours_3d_03__orange_will", "Un salon ne vit pas longtemps avec les clients de passage.", "Tu as un salon à {v} ? Dix tampons, une coupe offerte. Ton client suit sa carte sur son téléphone, et il sait combien de passages il lui reste."),
("contours_3d_01__rouge_brian", "Ses contours repoussent. C'est le bon moment pour lui écrire.", "Tu es barbier à {v} ? Tu choisis le délai, et le rappel part tout seul depuis ta carte de fidélité. Il le voit sur l'écran de son téléphone."),
("contours_3d_02__rouge_daniel", "Il aime ta coupe. Il a juste oublié de revenir.", "Tu as un barbershop à {v} ? Une carte de fidélité dans son téléphone garde ton nom sous ses yeux. Quand il passe près du salon, elle s'affiche."),
("contours_3d_03__vert_harry", "Le coiffeur d'à côté attend que ton client t'oublie.", "Tu es coiffeur à {v} ? Donne-lui ta carte de fidélité avant qu'il quitte le fauteuil. Il scanne, il donne son prénom, et son premier tampon est posé."),
("contours_3d_02__jaune_brian", "Quatre semaines sans le voir. Tu as perdu une coupe, peut-être un client.", "Tu tiens un salon de coiffure à {v} ? Tu vois qui revient et qui ne vient plus. Pour les absents, ta carte de fidélité envoie un rappel toute seule."),
]
A = [  # shawarma et jus
("shawarma_01__jaune_harry", "Le soir, ton client a le choix entre trois stands. Pourquoi le tien ?", "Tu vends des shawarmas à {v} ? Un tampon par shawarma, le dixième offert. Sa carte est dans son téléphone, et il sait où il en est."),
("shawarma_01__bleu_denise", "Il mange un shawarma ce soir. Il reste à savoir devant quel stand.", "Tu as un stand de shawarma à {v} ? En fin d'après-midi, envoie un message à tes clients. Il arrive en notification, depuis ta carte de fidélité."),
("jus_01__violet_charline", "Il fait chaud, elle a soif, et elle achète au premier vendeur venu.", "Tu as un bar à jus à {v} ? Quand elle passe près de chez toi, ta carte de fidélité s'affiche sur son téléphone. Elle sait qu'un jus l'attend."),
("shawarma_01__orange_henri", "Son ami goûte ton shawarma, et il revient avec deux autres.", "Tu vends des shawarmas à {v} ? Ton client partage ta carte sur WhatsApp, son ami vient, et ils gagnent un bonus tous les deux."),
("shawarma_01__rouge_brian", "Le stand d'en face est plein. Le tien attend.", "Tu tiens un stand de shawarma à {v} ? Pose un QR code sur le comptoir. Pendant que la viande grille, ton client prend sa carte et gagne son premier tampon."),
("jus_01__edge_emma", "Sous le soleil, elle marche. Et elle passe devant ton bar sans s'arrêter.", "Tu vends des jus naturels à {v} ? Avec ta carte de fidélité dans son téléphone, chaque verre compte. Au dixième, tu lui en offres un."),
]
TAGS = {"contours": ["#coiffeur #barbershop", "#barbier #contours"], "shawarma": ["#shawarma #streetfood", "#shawarma #fastfood"], "jus": ["#jusnaturel #bissap", "#jusnaturel #jusdefruits"]}
DOS = {"contours": "contours", "shawarma": "metiers_fidelia", "jus": "metiers_fidelia"}


def entree(k, h, i, x):
    v, a, t = x; f = v.split("_")[0]; idn, lab = v.split("__"); ville = ("douala", "yaounde")[(k + i) % 2]
    j = open(f"{R}/{idn}/variantes/{lab}.json", encoding="utf-8").read()
    m = {re.sub(r"_", " ", y) for y in re.findall(r"([A-Za-z_]+)\.mp3", j) if not y.startswith("voix")}
    assert len(m) == 1, (v, m)
    j = f"2027-01-{k + 1:02d}"
    return {"date": j, "heure": h, "video": v + ".mp4", "dossier": "jus" if "edge" in v else DOS[f],
            "description": f"{a}\n{t.format(v={'douala': 'Douala', 'yaounde': 'Yaoundé'}[ville])}\n{CTA}\n\nMusique : {m.pop()}, Kevin MacLeod (incompetech.com), licence CC BY 4.0\n\n#cameroun #afrique #{ville} {TAGS[f][k % 2]}",
            "essai": "oui", "instagram": "à programmer", "facebook": "non prévu", "lieu": ville, "style": "3d-blender" if f == "contours" else "montage", "ig_date": j, "ig_heure": h}


L = [entree(k, "12:30", 0, x) for k, x in enumerate(C)] + [entree(k, "15:30", 1, x) for k, x in enumerate(A)]
plan = {x["video"] for x in json.load(open("plan.json", encoding="utf-8"))}
assert not plan & {x["video"] for x in L} and len({x["description"] for x in L}) == len(L)
assert not re.search(r"[—–]|FCFA", str(L))
json.dump(L, open("nouvelles_top.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for x in L: print(x["date"], x["heure"], x["video"], x["lieu"], re.search("Musique : ([^,]+)", x["description"])[1])
