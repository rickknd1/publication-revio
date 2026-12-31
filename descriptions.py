"""Descriptions des Reels du 01/01/2027 et après : accroche en première ligne, puis métier et ville, puis appel à commenter.
  python descriptions.py            contrôle et affiche sans rien écrire
  python descriptions.py --ecrire   écrit plan.json (à pousser ensuite)
Musique et hashtags d'origine conservés. {v} devient la ville de la vidéo. « > » en tête de texte : nouvelle accroche."""
import json, re, sys

DEBUT = "2027-01-01"
T = {
"coiffeuse_domicile_dessin_01": "Tu coiffes à domicile à {v} ? Ta cliente garde ta carte de fidélité dans son téléphone, sans appli à installer. Un tampon par coiffure, et une bonne raison de te rappeler.",
"pressing_01__vert_henri": ">Ton client ne dépose plus jamais ses chemises chez le concurrent.|Tu as un pressing à {v} ? Chaque dépôt ajoute un tampon sur sa carte, dans son téléphone. Il voit ce qu'il lui manque avant sa récompense, alors il revient chez toi.",
"photo_dessin_01": "Tu es photographe à {v} ? Après la séance, ton client repart avec ta carte de fidélité dans son téléphone. Au prochain anniversaire, il sait qui appeler.",
"gaz_dessin_01": "Tu livres le gaz à {v} ? Envoie ta carte de fidélité par WhatsApp après la livraison. Elle reste dans le téléphone du client, et c'est toi qu'il retrouve quand la bouteille est vide.",
"restaurant_3d_01__rouge_yves": "Tu tiens un restaurant à {v} ? Pose un QR code sur la table : le client le scanne et repart avec ta carte dans son téléphone. Quand il passe près de chez toi, elle s'affiche.",
"pyjama_dessin_01": "Tu vends des pyjamas à {v} ? Avec une carte de fidélité dans son téléphone, chaque achat la rapproche d'un cadeau. Et si elle ne vient plus, un rappel part tout seul.",
"jusbar_jouet_01": "Tu as un bar à jus à {v} ? Un tampon par verre, un cadeau quand la carte est pleine. Elle la garde dans son téléphone, à côté de sa carte d'embarquement et de ses billets.",
"deco_dessin_01": "Tu vends de la décoration à {v} ? Après le coussin viennent les rideaux, puis la lampe. Ta carte de fidélité reste dans son téléphone et lui rappelle où elle a commencé.",
"cafe_3d_01__bleu_brian": "Tu as un café à {v} ? Un après-midi calme, tu envoies un message à tes clients. Il arrive en notification sur leur téléphone, depuis ta carte de fidélité.",
"ongles_dessin_02": "Tu fais les ongles à domicile à {v} ? Ta carte de fidélité reste dans son téléphone, avec ton nom dessus. Elle ne fouille plus ses messages pour te retrouver.",
"shawarma_dessin_01": "Tu vends des shawarmas à {v} ? Un tampon par passage, et le prochain cadeau s'affiche sur son téléphone. Rien à installer pour lui, juste un QR code à scanner.",
"barbier_prix_3d_01__rouge_gerard": "Tu as un barbershop à {v} ? Il y aura toujours moins cher que toi au coin de la rue. Une carte de fidélité donne à ton client une raison de rester : chaque coupe compte pour son cadeau.",
"soin_dessin_01": "Tu es esthéticienne à domicile à {v} ? Ta cliente scanne le QR code sur ton téléphone, et la carte est dans le sien. Rien à imprimer, rien de plus à porter.",
"tresses_jouet_01": "Tu fais des tresses à {v} ? Donne-lui une carte où chaque coiffure ajoute un tampon. Si elle tarde à revenir, un rappel part tout seul sur son téléphone.",
"livre_dessin_01": "Tu as une librairie à {v} ? Un tampon par livre, et un cadeau au bout. Ton lecteur suit sa carte sur son téléphone, et il pense à toi avant de commander ailleurs.",
"restaurant_3d_01__bleu_brian": ">Tes meilleurs clients habitent à trois rues. Ils ont juste oublié de revenir.|Ton restaurant est à {v} ? Une fois ta carte de fidélité dans leur téléphone, tu peux leur écrire le plat du jour. Le message arrive en notification, sans SMS à payer.",
"enfant_dessin_01": "Tu vends des vêtements d'enfants à {v} ? Il grandit, elle rachète. Avec ta carte de fidélité dans son téléphone, chaque taille de plus est un tampon chez toi.",
"boulangerie_01__orange_brian": ">Plus un seul client n'achète son pain chez le voisin.|Tu as une boulangerie à {v} ? Il achète du pain tous les matins. Avec un tampon à chaque passage et un cadeau au bout, il a une raison de faire ces dix mètres de plus.",
"ongles_3d_01__vert_yvette": ">Pas un ongle ne repousse sans que ta cliente revienne.|Tu es prothésiste ongulaire à {v} ? Au bout de quelques semaines sans passage, un rappel part tout seul sur son téléphone. Tu n'as pas à courir après elle.",
"perruque_dessin_02": "Tu vends des perruques en ligne à {v} ? Envoie le lien de ta carte de fidélité par WhatsApp. Elle l'ajoute à son téléphone, et ta boutique ne se perd plus dans ses abonnements.",
"fleuriste_jouet_01": "Tu es fleuriste à {v} ? Il y a la fête des mères, les mariages, les anniversaires. Ta carte de fidélité reste dans son téléphone toute l'année, et tu peux lui écrire avant chaque date.",
"repare_dessin_01": "Tu répares des téléphones à {v} ? Une fois l'écran changé, ajoute ta carte de fidélité sur l'appareil. À la prochaine chute, ton nom est déjà dedans.",
"contours_3d_03__jaune_jessica": "Tu es coiffeur à {v} ? Des contours propres tiennent peu de temps, et ton client le sait. Ta carte de fidélité lui envoie un rappel sur son téléphone quand il tarde à revenir.",
"jouet_dessin_01": "Tu as un magasin de jouets à {v} ? Quand ce papa passe près de chez toi, ta carte de fidélité s'affiche sur son téléphone. Difficile de rentrer les mains vides.",
"jus_01__vert_ariane": ">Ta cliente ne boit plus jamais son bissap ailleurs.|Tu vends des jus naturels à {v} ? Elle scanne ton QR code, donne son prénom, et sa carte est prête. Ensuite, un tampon par bouteille.",
"epice_dessin_01": "Tu vends des épices à {v} ? Un pot se vide sans prévenir. Avec ta carte de fidélité dans son téléphone, elle voit combien il lui en reste avant son cadeau, et elle rachète chez toi.",
"cafe_dessin_01": "Tu tiens un café à {v} ? Lui, il vient déjà. Donne-lui une carte où chaque café compte, et il aura une raison de choisir ta table demain aussi.",
"restaurant_dessin_01": "Tu as un restaurant à {v} ? Le jour de son anniversaire, un message part tout seul depuis ta carte de fidélité. Il sait où réserver, et il ne vient pas seul.",
"bougie_dessin_01": "Tu vends des bougies à {v} ? Quand la sienne est finie, ta carte de fidélité est encore dans son téléphone. Un rappel, un tampon de plus, et elle en rallume une.",
"barbier_prix_3d_01__orange_denise": ">Baisser tes prix, ton voisin peut le faire aussi. Et après ?|Tu es barbier à {v} ? Récompense plutôt ceux qui reviennent. Un tampon par coupe, un cadeau quand la carte est pleine, et tout se passe dans leur téléphone.",
"lessive_dessin_01": "Tu laves et repasses le linge à {v} ? Une carte dans le téléphone ne passe pas à la machine. Ton client garde ses tampons, et toi, tu n'as plus rien à réimprimer.",
"coiffure_01__orange_charline": ">Tes clientes ne vont plus jamais se faire tresser chez la voisine.|Tu as un salon de coiffure à {v} ? Chaque cliente peut partager ta carte sur WhatsApp. Son amie vient, et elles gagnent un bonus toutes les deux.",
"tasse_dessin_01": "Tu personnalises des tasses et des tee-shirts à {v} ? Elle a commandé pour un anniversaire, il y en aura d'autres. Ta carte de fidélité garde le contact entre deux commandes.",
"mode_jouet_01": "Tu as une boutique de mode à {v} ? Un nouvel arrivage, un message, et tes clientes le reçoivent en notification sur leur téléphone. Celles qui achètent gagnent un tampon.",
"massage_dessin_01": "Tu fais des massages à {v} ? Il se sent mieux, puis il oublie de reprendre rendez-vous. Ta carte de fidélité le relance toute seule après quelques semaines.",
"ordi_dessin_01": "Tu vends du matériel informatique à {v} ? Donne-lui ta carte de fidélité avec l'ordinateur. Chaque accessoire acheté chez toi le rapproche d'un cadeau.",
"maquilleuse_dessin_01": "Tu es maquilleuse à {v} ? Fais-lui scanner le QR code sur ton téléphone avant de ranger tes pinceaux. Au mariage suivant, ta carte est déjà dans son téléphone.",
"boulangerie_dessin_01": "Tu as une boulangerie à {v} ? Pour avoir ta carte de fidélité, elle donne juste son prénom. Demain, tu l'accueilles par son nom et tu ajoutes son tampon.",
"sport_dessin_01": "Tu vends des tenues de sport à {v} ? Les bonnes résolutions passent, ta carte de fidélité reste dans son téléphone. Une nouvelle collection arrive, tu lui envoies un message.",
"barbier_humain_01": "Tu es barbier à {v} ? Il se coupe les cheveux toutes les deux semaines, chez toi ou chez un autre. Un tampon par coupe lui donne envie de finir sa carte dans ton fauteuil.",
"cuisine_dessin_01": "Tu vends des ustensiles de cuisine à {v} ? Celle-là reviendra pour la huitième poêle. Mets-lui une carte de fidélité dans son téléphone, et préviens-la dès le prochain arrivage.",
"import_dessin_01": "Tu fais de l'import depuis la Chine ou Dubaï, à {v} ? À la livraison, envoie le lien de ta carte par WhatsApp. Au prochain groupage, tes anciens clients reçoivent la nouvelle en premier.",
"coiffure_dessin_01": "Tu as un salon de coiffure à {v} ? Elle est déjà contente de toi, il lui manque un rappel. Il part tout seul depuis ta carte de fidélité, rangée dans son téléphone.",
"barbier_dessin_01": "Tu es barbier à {v} ? Avec une carte à tampons, la taille de barbe compte autant que la coupe. Il laisse le rasoir à la maison et revient dans ton salon.",
"drap_dessin_01": "Tu vends du linge de lit à {v} ? Elle ne pense pas à changer ses draps, elle attend une occasion. Un message sur son téléphone, depuis ta carte de fidélité, peut en être une.",
"patissier_jouet_01": "Tu es pâtissier à {v} ? Une seule cliente connaît huit dates d'anniversaire. Donne-lui une carte de fidélité où chaque gâteau compte, et elle te commandera les suivants.",
"cours_dessin_01": "Tu donnes des cours à domicile à {v} ? La note est bonne, la maman est contente. C'est le moment de lui donner ta carte : elle peut la partager à ses amies sur WhatsApp.",
"pressing_dessin_01": "Tu as un pressing à {v} ? Les draps, les chemises, les rideaux, elle pourrait te les confier aussi. Avec un tampon à chaque dépôt, elle a une raison d'essayer.",
"crochet_dessin_01": "Tu fais du crochet à {v} ? Celle qui a acheté le sac voudra peut-être le chapeau. Glisse le QR code de ta carte de fidélité dans le paquet, elle te retrouvera facilement.",
"karite_dessin_01": "Tu vends du karité à {v} ? Quand le pot est vide, toute la maison en réclame. Ta carte de fidélité est dans son téléphone, et le prochain pot ajoute un tampon.",
"wrap_jouet_01": "Tu tiens un snack à {v} ? Quand il a faim et qu'il passe près de chez toi, ta carte de fidélité s'affiche sur son téléphone. Il lui manque deux tampons, il s'arrête.",
"menager_dessin_01": "Tu vends de l'électroménager à {v} ? Après le mixeur, il lui faudra un fer, une bouilloire, un ventilateur. Ta carte de fidélité garde le lien entre deux achats.",
"graphiste_dessin_01": "Tu es graphiste à {v} ? Après le logo viennent les affiches, les menus, les cartes de visite. Envoie-lui ta carte de fidélité avec le fichier final, et chaque commande compte.",
"visage_dessin_01": "Tu vends des soins du visage à {v} ? Quand elle tarde à racheter, un rappel part tout seul sur son téléphone. Tu choisis le délai, la carte fait le reste.",
"formation_dessin_01": "Tu vends des formations en ligne depuis {v} ? Un élève content en amène d'autres. Avec ta carte de fidélité, il partage son lien sur WhatsApp, et son ami et lui gagnent un bonus.",
"entretien_dessin_01": "Tu vends des produits d'entretien à {v} ? Elle rachète tous les mois, autant que ce soit chez toi. Un tampon par bidon, un cadeau quand la carte est pleine.",
"barbe_dessin_01": "Tu vends des produits pour la barbe à {v} ? Le flacon se vide, il en faut un autre. Avec ta carte de fidélité dans son téléphone, il sait où racheter et ce qu'il va gagner.",
"cm_dessin_01": "Tu es community manager à {v} ? Récompense les mois qui s'enchaînent : un tampon par mois de collaboration, et un visuel offert au bout. Ta cliente suit sa carte sur son téléphone.",
"langue_dessin_01": "Tu donnes des cours d'anglais à {v} ? Un tampon par cours, et elle voit ses progrès sur sa carte. Si elle disparaît deux semaines, un rappel part tout seul.",
"coachligne_dessin_01": "Tu es coach en ligne à {v} ? Envoie ta carte de fidélité par WhatsApp après la première séance. Chaque rendez-vous ajoute un tampon, et le cadeau, c'est toi qui le choisis.",
"institut_jouet_01": "Tu as un institut à {v} ? Elle en a besoin plus souvent qu'elle ne le croit. Avec ta carte de fidélité, un rappel arrive sur son téléphone quand elle n'est pas venue depuis longtemps.",
"impression_dessin_01": "Tu as une imprimerie à {v} ? Il commandera aussi des flyers et des tampons, si ton nom lui revient. Ta carte de fidélité reste dans son téléphone, avec un cadeau à la clé.",
"spa_dessin_01": "Tu as un spa à {v} ? Une semaine creuse, tu envoies un message à tes clientes. Il s'affiche sur leur téléphone, depuis ta carte de fidélité.",
"salle_dessin_01": "Tu as une salle de sport à {v} ? Un tampon par séance, et il voit qu'il avance. Quand il ne vient plus, un rappel part tout seul avant qu'il abandonne.",
"boutique_dessin_01": "Tu as une boutique à {v} ? Avant qu'elle sorte, fais-lui scanner ton QR code. Elle repart avec ta carte dans son téléphone, et tu peux la prévenir quand sa taille arrive.",
"para_dessin_01": "Tu as une parapharmacie à {v} ? Le savon, la crème, le dentifrice : chaque passage ajoute un tampon. Il prend l'habitude de tout acheter chez toi.",
"parfum_dessin_01": "Tu vends des parfums à {v} ? Règle un rappel sur la durée d'un flacon. Il part tout seul depuis ta carte de fidélité, juste avant qu'elle en cherche un autre.",
"gateau_dessin_01": "Tu fais des gâteaux à {v} ? Le jour de son anniversaire, un message part tout seul depuis ta carte de fidélité. Les six autres de la maison ont aussi une date.",
"jus_dessin_01": "Tu vends des jus à {v} ? Donne-lui une carte à tampons dès le premier verre. Elle est dans son téléphone, il n'a rien à installer, et le prochain passage compte déjà.",
}
VILLE = {"douala": "Douala", "yaounde": "Yaoundé"}
CTA = "Commente CARTE, on crée la tienne gratuitement."


def refaire(plan):
    vus = set()
    for x in plan:
        if x["date"] < DEBUT: continue
        cle = x["video"].removesuffix(".mp4"); t = T[cle]; vus.add(cle)
        assert x["instagram"] == "à programmer", x["video"]
        L = [l.strip() for l in x["description"].split("\n") if l.strip()]
        musique = [l for l in L if l.startswith("Musique")]; tags = [l for l in L if l.startswith("#")]
        assert len(tags) == 1 and len(tags[0].split()) == 5 and tags[0].startswith(f"#cameroun #afrique #{x['lieu']} "), x["video"]
        accroche = L[1] if L[0].startswith("Commerçants") else L[0]
        if t.startswith(">"): accroche, t = t[1:].split("|")
        x["description"] = "\n\n".join(["\n".join([accroche, t.format(v=VILLE[x["lieu"]]), CTA])] + musique + tags)
    assert vus == set(T), set(T) - vus


if __name__ == "__main__":
    plan = json.load(open("plan.json", encoding="utf-8")); refaire(plan)
    D = [x for x in plan if x["date"] >= DEBUT]
    assert len({x["description"].split("\n")[0] for x in D}) == len(D), "accroche en double"
    for x in D:
        d = x["description"]
        assert VILLE[x["lieu"]] in d and len(d) < 2200, x["video"]
        assert not re.search(r"[—–\U0001F000-\U0001FAFF]|FCFA|\d+ ?F\b|\{|\bPOV\b", d), d
        print(x["video"], len(d), "|", d.split("\n")[0], "|", "sans musique" if "Musique" not in d else "")
    print(len(D), "descriptions")
    if "--ecrire" in sys.argv: json.dump(plan, open("plan.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
