#!/usr/bin/env python3
"""Génère les fiches produits de la boutique Mandoline à partir du catalogue Microstore.

Entrée : catalogue-synthe-hiver-2026.txt (une ligne par référence, extrait du Google Sheet
« MICROSTORE AJOUT PRODUITS », onglet SYNTHE HIVER 2026, couleurs en stock seulement).
Sorties :
  - shopify-fiches-produits.csv : import Shopify (brouillons, non publiés) ;
  - fiches-produits-relecture.xlsx : une ligne par fiche, pour relecture par Loïc.

Règles appliquées (AGENT.md + mémoire projet) : vouvoiement, ton chic et chaleureux, jamais
« cuir » ni matière animale, synthétique présenté comme un choix, aucune promesse non vérifiée
(pas d'imperméabilité ; dimensions relevées sur les photos catalogue Dropbox, jamais inventées), pas d'emoji, pas de marque concurrente.
Prix public = prix de gros x 4, arrondi au ,90 le plus proche (décision du 06/12/2026).

Usage : python3 generer_fiches.py [--coef 4] [--refs 88332,2871,...]
"""
import argparse
import json
import csv
import hashlib
import re
import sys
import unicodedata
from pathlib import Path

ICI = Path(__file__).resolve().parent

COULEURS = {
    "BLACK": "Noir", "WHITE": "Blanc", "BEIGE": "Beige", "CAMEL": "Camel", "TAUPE": "Taupe",
    "S.TAUPE": "Taupe", "SABLE": "Sable", "FAUVE": "Fauve", "MOKA": "Moka", "COFFEE": "Café",
    "BROWN": "Marron", "PRUNE": "Prune", "GRENAT": "Grenat", "VIOLINE": "Violine",
    "KAKI": "Kaki", "NAVY": "Marine", "BLUE": "Bleu", "PETROLE": "Bleu pétrole",
    "CANARD": "Bleu canard", "GREEN": "Vert", "GREY": "Gris", "RED": "Rouge",
    "BRIQUE": "Brique", "ORANGE": "Orange", "MOUTARDE": "Moutarde", "FUCHSIA": "Fuchsia",
    "GOLD": "Doré", "LEO.CAMEL": "Léopard camel",
}

# Corrections de libellés (orthographe, accords, mots interdits)
CORRECTIONS = [
    (r"imitation croûte de cuir", "toucher velouté"),
    (r"effet cuir épais", "effet grainé épais"),
    (r"\bcuir\b", ""),
    (r"suèdine", "suédine"),
    (r"porté-clé|porte-clé", "porte-clés"),
    (r"porte-clés protège lunette", "porte-clés protège-lunettes"),
    (r"^Hobo bag", "Sac hobo"),
    (r"motifs léopard", "motif léopard"),
    (r"double sacs", "double sac"),
    (r"^Porte-feuille", "Portefeuille"),
    (r"^Sac besace", "Besace"),
    (r"demi lune", "demi-lune"),
    (r"Sac 48[hH]", "Sac 48 h"),
    (r"48h", "48 h"),
    (r"anses réglable\b", "anses réglables"),
    (r"comporte plusieurs compartiments", "à plusieurs compartiments"),
    (r"déco anneau", "anneau décoratif"),
    (r"avec déco serrure", "détail serrure"),
    (r"Pochette fourni\b", "Pochette fournie"),
    (r"(Besace) carré\b", r"\1 carrée"),
    (r"(Besace) tressé\b", r"\1 tressée"),
    (r"(Besace) ajouré\b", r"\1 ajourée"),
    (r"(Besace) quadrillé\b", r"\1 quadrillée"),
    (r"(Besace multipoche) clouté\b", r"\1 cloutée"),
    (r"(Besace) multipoche clouté\b", r"\1 multipoche cloutée"),
    (r"(Sac besace) clouté", r"Besace cloutée"),
    (r"(Besace) imitation", r"\1"),
    (r"sur le devant", "devant"),
    (r",\s*$", ""),
    (r"\s+,", ","),
    (r"\s{2,}", " "),
]

# Type Shopify d'après la catégorie Microstore (le nom l'emporte pour les pochettes téléphone)
TYPES = {
    "PORTE-FEUILLES": "Portefeuille", "BESACES": "Besace", "FORMATS A4": "Sac format A4",
    "SACS DE VOYAGE 48H": "Sac de voyage", "SACS À MAIN": "Sac", "POCHETTES TÉLÉPHONE": "Pochette téléphone",
    "POCHETTES": "Pochette", "SACS BANANES": "Sac banane",
}
PETITE_MARO = {"Portefeuille", "Pochette téléphone"}

# Accroches par forme : plusieurs variantes, choisies de façon stable selon la référence
ACCROCHES = {
    "hobo": ["Une forme souple et enveloppante, qui épouse vos mouvements du matin au soir.",
             "Sa ligne arrondie et décontractée donne de l'allure aux tenues les plus simples."],
    "bowling": ["La forme bowling, ronde et structurée, revient avec élégance.",
                "Un sac bowling à l'allure affirmée, aussi juste au bureau qu'en week-end."],
    "demi-lune": ["Sa courbe en demi-lune dessine une silhouette douce et moderne.",
                  "Une forme demi-lune, ronde et graphique, qui se glisse dans toutes vos journées."],
    "baguette": ["Le sac baguette se cale sous l'épaule et fait toute la différence sur une tenue.",
                 "Petit, allongé, tellement chic : le baguette donne le ton."],
    "seau": ["La forme seau, généreuse et facile, pour tout emporter avec style."],
    "trapèze": ["Une ligne trapèze nette et structurée, pensée pour les journées bien remplies."],
    "cabas": ["Assez grand pour toute une journée, assez beau pour le soir.",
              "Un cabas généreux qui suit le rythme de vos journées, du bureau aux courses."],
    "voyage": ["Pour un week-end improvisé ou deux jours loin de tout, il emporte l'essentiel avec allure.",
               "Le compagnon des escapades : spacieux, élégant, prêt à partir."],
    "besace": ["Portée en bandoulière, elle vous suit partout, sans jamais vous encombrer.",
               "Une besace facile à vivre, à porter du matin au soir.",
               "Compacte et pratique, elle accompagne vos journées, de la première course au dernier rendez-vous."],
    "banane": ["À la taille ou en travers du buste, la banane se porte comme vous l'entendez."],
    "pochette téléphone": ["Votre téléphone, vos cartes, et vous voilà prête.",
                           "Le petit format qui change tout : le téléphone toujours à portée de main."],
    "pochette": ["Une pochette qui se glisse partout, et qui habille une tenue en un instant.",
                 "Pour les soirées, les dîners ou les journées légères, l'essentiel et rien de plus."],
    "portefeuille": ["Le complément de votre sac : tout est rangé, tout est à sa place.",
                     "Petit, soigné, à assortir à votre sac préféré."],
    "main": ["Porté à la main ou au creux du coude, il donne de la tenue à toutes vos silhouettes."],
    "format A4": ["Assez grand pour vos documents au format A4, assez élégant pour vous suivre partout.",
                  "Le sac des journées chargées : vos dossiers au format A4 y trouvent leur place."],
    "épaule": ["Il se glisse à l'épaule et accompagne le rythme de vos journées.",
               "Un sac porté épaule qui va avec tout, du jean au manteau long.",
               "Facile à porter, facile à aimer : le sac que l'on attrape chaque matin."],
}

# Détails : (motif dans le nom, phrase). L'ordre fixe la priorité ; 3 phrases au plus.
DETAILS = [
    (r"réversible", "Réversible, il change d'allure en un geste."),
    (r"double sac|compartiments séparés|double compartiment", "Deux espaces pour ranger chaque chose à sa place."),
    (r"moumoute", "Sa moumoute toute douce apporte une note chaleureuse à l'hiver."),
    (r"doudoune", "Sa matière doudoune, moelleuse, est faite pour la saison froide."),
    (r"velours côtelé", "Le velours côtelé lui donne une allure douce et chaleureuse."),
    (r"imprimé tressé", "Son imprimé effet tressé joue sur le relief et la texture."),
    (r"bordures tressées|tresses|tressé sur les bords", "Des détails tressés soulignent sa ligne."),
    (r"tressé", "Le tressage lui donne du relief et une texture qui accroche le regard."),
    (r"ajouré", "Son travail ajouré allège la silhouette."),
    (r"franges", "Les franges ajoutent du mouvement à chacun de vos pas."),
    (r"clouté|clous", "Ses clous ajoutent une touche d'éclat."),
    (r"oeillets|œillets", "Les œillets dessinent un détail graphique."),
    (r"sangles décoratives", "Des sangles décoratives structurent sa silhouette."),
    (r"matelassé", "Le matelassage apporte une touche couture."),
    (r"patchwork", "L'effet patchwork joue avec les nuances."),
    (r"losanges", "Le motif losanges signe son allure."),
    (r"quadrillé", "Un motif quadrillé, graphique et intemporel."),
    (r"motif géométrique", "Un motif géométrique pour une touche graphique."),
    (r"avec motif", "Son motif lui donne une personnalité bien à elle."),
    (r"irisé", "Sa finition irisée change de reflet avec la lumière."),
    (r"python", "L'imprimé python apporte une note sauvage, sans excès."),
    (r"reptile", "L'imprimé reptile apporte une note sauvage, sans excès."),
    (r"léopard", "L'imprimé léopard, le classique qui réveille une tenue."),
    (r"imprimé animal", "Un détail imprimé animal pour une touche d'audace."),
    (r"vernis|verni", "Sa finition vernie capte la lumière."),
    (r"vinyle", "Sa finition vinyle accroche la lumière."),
    (r"effet glacé", "Son effet glacé lui donne un éclat discret."),
    (r"effet grainé", "Sa matière épaisse lui donne une belle tenue."),
    (r"délavé", "Son effet délavé lui donne une allure décontractée."),
    (r"surpiqûres", "Des surpiqûres soulignent sa ligne."),
    (r"empiècements|bi-matière", "Le jeu de matières lui donne de la profondeur."),
    (r"toucher velouté|façon suédine|toucher suédine", "Son toucher velouté apporte douceur et profondeur à la couleur."),
    (r"pompon", "Un pompon pour la touche de fantaisie."),
    (r"protège-lunettes", "Il est accompagné d'un porte-clés protège-lunettes."),
    (r"porte-clés", "Un porte-clés l'accompagne."),
    (r"détail serrure", "Le détail serrure lui donne un air couture."),
    (r"anneau", "Un anneau décoratif pour la touche finale."),
    (r"languette", "Une languette souligne sa ligne."),
    (r"fermoir", "Son fermoir ferme le sac avec élégance."),
    (r"pochette intérieure", "Une pochette intérieure garde l'essentiel à portée de main."),
    (r"avec porte-monnaie|et porte-monnaie", "Un porte-monnaie l'accompagne."),
    (r"compartiment ordinateur", "Un compartiment dédié accueille votre ordinateur."),
    (r"multipoche|multizip|3 compartiments|plusieurs compartiments|compartiments", "Ses compartiments rangent tout à sa place."),
    (r"2 zips|double zip|double poches|2 poches", "Ses doubles poches gardent l'essentiel à portée de main."),
    (r"zip devant|poche devant|poche latérale|zips sur les côtés", "Une poche extérieure pour ce que l'on attrape sans y penser."),
    (r"anses? réglables?", "Son anse réglable s'adapte à votre façon de le porter."),
    (r"longue bandoulière", "Fournie avec une longue bandoulière et une lanière, elle se porte de deux façons."),
    (r"aimanté", "Sa fermeture aimantée s'ouvre et se ferme d'un geste."),
    (r"cartes", "Des rangements pensés pour vos cartes et votre monnaie."),
    (r"épuré", "Une ligne épurée qui va avec tout."),
    (r"structuré", "Sa forme structurée garde une belle tenue."),
    (r"rabat", "Son rabat lui donne une ligne nette."),
]

MATIERES = {
    "Synthétique": "Matière synthétique", "Suédine": "Suédine, matière synthétique au toucher doux",
    "Moumoute": "Moumoute synthétique", "Doudoune": "Matière doudoune synthétique",
    "Velours côtelé": "Velours côtelé",
}

CAPSULES = [
    (r"tress", "Tressé"), (r"clouté|clous", "Clouté"), (r"franges", "Franges"),
    (r"python|reptile|léopard|imprimé animal", "Imprimé animal"),
    (r"moumoute|doudoune|velours", "Matières douces"), (r"suédine|velouté", "Toucher velouté"),
]

MOTS_INTERDITS = [r"\bcuir\b", r"caractère", r"grossiste", r"revendeur", r"pas cher", r"parisien", r"mains libres, allure intacte", r"imperméable",
                  r"résist", r"\bx ?3\b", r"\bx ?4\b", r"coefficient", r"marge"]

EN_TETES = [
    "Title", "URL handle", "Description", "Vendor", "Product category", "Type", "Tags",
    "Published on online store", "Status", "SKU", "Barcodes", "Option1 name", "Option1 value",
    "Price", "Compare-at price", "Cost per item", "Charge tax", "Inventory tracker",
    "Inventory quantity", "Continue selling when out of stock", "Weight value (grams)",
    "Weight unit for display", "Requires shipping", "Fulfillment service", "Product image URL",
    "Image position", "Image alt text", "Variant image URL", "Gift card", "SEO title",
    "SEO description",
]


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def nettoyer(nom):
    n = nom.strip()
    for motif, rempl in CORRECTIONS:
        n = re.sub(motif, rempl, n)
    n = n.strip(" ,")
    return n[:1].upper() + n[1:]


def forme(nom, type_):
    n = nom.lower()
    if type_ == "Pochette téléphone" or "pochette téléphone" in n:
        return "pochette téléphone"
    for cle in ["hobo", "bowling", "baguette", "seau", "trapèze", "demi-lune"]:
        if cle in n:
            return cle
    if re.search(r"cabas|shopping|fourre-tout", n):
        return "voyage" if type_ == "Sac de voyage" else "cabas"
    if type_ == "Sac de voyage" or "48 h" in n:
        return "voyage"
    if type_ == "Portefeuille":
        return "portefeuille"
    if type_ == "Sac banane" or n.startswith("banane"):
        return "banane"
    if n.startswith("pochette"):
        return "pochette"
    if n.startswith("besace") or "bandoulière" in n:
        return "besace"
    if "porté main" in n or n.startswith("sac à main"):
        return "main"
    if "format a4" in n or type_ == "Sac format A4":
        return "format A4"
    return "épaule"


def facon_de_porter(nom, f, type_):
    n = nom.lower()
    if f == "voyage":
        return "Sac de voyage"
    if f == "cabas":
        return "Cabas"
    if "porté main" in n or n.startswith("sac à main") or f == "main":
        return "Porté main"
    if f in ("besace", "banane") or "bandoulière" in n or "pochette bandoulière" in n:
        return "Bandoulière"
    if f in ("pochette", "pochette téléphone", "portefeuille"):
        return None
    if f == "baguette":
        return "Porté épaule"
    return "Porté épaule"


def choisir(liste, ref):
    h = int(hashlib.md5(ref.encode()).hexdigest(), 16)
    return liste[h % len(liste)]


def details(nom):
    n = nom.lower()
    phrases, deja = [], set()
    for motif, phrase in DETAILS:
        if re.search(motif, n) and phrase not in deja:
            # évite deux phrases sur la même idée (porte-clés / protège-lunettes, tressé)
            if motif == r"porte-clés" and any("porte-clés" in p for p in phrases):
                continue
            if motif == r"tressé" and any("tress" in p for p in phrases):
                continue
            if motif == r"reptile" and any("python" in p for p in phrases):
                continue
            phrases.append(phrase)
            deja.add(phrase)
        if len(phrases) == 3:
            break
    return phrases


def coloris_phrase(couleurs, ref):
    if len(couleurs) == 1:
        return f"Disponible en {couleurs[0].lower()}."
    n = len(couleurs)
    return choisir([f"Sa matière, légère à porter et facile à vivre, se décline en {n} coloris.",
                    f"Disponible en {n} coloris, pour l'assortir à toutes vos envies.",
                    f"À chaque envie, son coloris : {n} teintes au choix."], ref + "c")


def matiere(compo, nom):
    n = nom.lower()
    if re.search(r"toucher velouté|façon suédine|toucher suédine", n) and compo == "Synthétique":
        return "Matière synthétique au toucher velouté"
    return MATIERES.get(compo, "Matière synthétique")


DIMS_FICHIER = ICI / "dimensions-catalogue-hiver-2026.json"
_DIMS = {re.sub(r"\(.*\)", "", k): v for k, v in json.load(open(DIMS_FICHIER, encoding="utf-8")).items()} \
    if DIMS_FICHIER.exists() else {}


def dimensions(ref):
    """Dimensions lues sur la photo catalogue Dropbox (/_2026 HIVER/Catalogue), dans l'ordre de la photo."""
    d = _DIMS.get(ref)
    return " × ".join(d) + " cm" if d else "[à compléter]"


def prix_public(gros, coef):
    return f"{round(gros * coef + 0.10) - 0.10:.2f}"


def lire(chemin):
    produits = []
    with open(chemin, encoding="utf-8") as f:
        lignes = f.read().splitlines()[1:]
    for l in lignes:
        if not l.strip():
            continue
        ref, nom, pg, cat, compo, theme, poids, achat, cols = l.split("|")
        couleurs = []
        for c in cols.split("/"):
            c = c.strip().upper()
            if c and COULEURS.get(c, c.title()) not in couleurs:
                couleurs.append(COULEURS.get(c, c.title()))
        produits.append(dict(ref=ref, nom_source=nom, gros=float(pg.replace(",", ".")), cat=cat,
                             compo=compo, theme=theme, poids=poids, achat=achat, couleurs=couleurs))
    return produits


def fiche(p, coef):
    nom = nettoyer(p["nom_source"])
    type_ = "Pochette téléphone" if nom.lower().startswith("pochette téléphone") else TYPES.get(p["cat"], "Sac")
    f = forme(nom, type_)
    porte = facon_de_porter(nom, f, type_)
    accroche = choisir(ACCROCHES[f], p["ref"])
    dets = details(nom)
    mat = matiere(p["compo"], nom)
    couleurs = p["couleurs"]
    puces = []
    if porte and porte != "Sac de voyage":
        puces.append("Se porte : " + {"Porté épaule": "à l'épaule", "Bandoulière": "en bandoulière",
                                       "Porté main": "à la main", "Cabas": "à l'épaule ou à la main"}[porte])
    puces += [f"Matière : {re.sub(r'^Matière (synthétique|doudoune)', lambda m: m.group(1).capitalize(), mat)}", f"Coloris : {', '.join(couleurs)}", f"Dimensions : {dimensions(p['ref'])}",
              f"Référence : {p['ref']}"]
    dets = dets + [coloris_phrase(couleurs, p["ref"])]
    corps = f"<p>{accroche}</p><p>{' '.join(dets)}</p>"
    corps += "<ul>" + "".join(f"<li>{x}</li>" for x in puces) + "</ul>"
    tags = ["Mandoline", "Automne Hiver 2026"] + ([porte] if porte else [])
    if type_ in PETITE_MARO:
        tags.append("Petite maroquinerie")
    if "format a4" in nom.lower() or type_ == "Sac format A4":
        tags.append("Format A4")
    for motif, cap in CAPSULES:
        if re.search(motif, (nom + " " + p["compo"]).lower()) and cap not in tags:
            tags.append(cap)
    tags += [f"Couleur_{c}" for c in couleurs]
    texte_controle = " ".join([nom, accroche] + dets + puces).lower()
    alertes = [m for m in MOTS_INTERDITS if re.search(m, texte_controle)]
    return dict(ref=p["ref"], titre=f"{nom} · {p['ref']}", nom=nom, nom_source=p["nom_source"].strip(),
                handle=slug(f"{nom} {p['ref']}"), type=type_, forme=f, porte=porte or "",
                accroche=accroche, details=" ".join(dets), puces=puces, description=corps,
                couleurs=couleurs, prix=prix_public(p["gros"], coef), gros=p["gros"], poids=p["poids"],
                tags=tags, matiere=mat, alertes=alertes,
                seo_titre=f"{nom} | Mandoline"[:70],
                seo_desc=(f"{nom} Mandoline, en {', '.join(couleurs).lower()}. {accroche}")[:160])


def ecrire_csv(fiches, chemin):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EN_TETES)
        w.writeheader()
        for fi in fiches:
            cat = ("Apparel & Accessories > Handbags, Wallets & Cases > Wallets & Money Clips"
                   if fi["type"] == "Portefeuille" else "Apparel & Accessories > Handbags, Wallets & Cases > Handbags")
            for i, c in enumerate(fi["couleurs"]):
                l = {k: "" for k in EN_TETES}
                l.update({"URL handle": fi["handle"], "Option1 value": c, "SKU": f"{fi['ref']}-{slug(c).upper()}",
                          "Price": fi["prix"], "Charge tax": "TRUE", "Continue selling when out of stock": "CONTINUE",
                          "Weight value (grams)": fi["poids"], "Weight unit for display": "g",
                          "Requires shipping": "TRUE", "Fulfillment service": "manual"})
                if i == 0:
                    l.update({"Title": fi["titre"], "Description": fi["description"], "Vendor": "Mandoline",
                              "Product category": cat, "Type": fi["type"], "Tags": ", ".join(fi["tags"]),
                              "Published on online store": "FALSE", "Status": "draft", "Option1 name": "Couleur",
                              "Gift card": "FALSE", "SEO title": fi["seo_titre"], "SEO description": fi["seo_desc"]})
                w.writerow(l)


def ecrire_xlsx(fiches, ecartes, chemin):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "Fiches produits"
    cols = ["Référence", "Titre boutique", "Nom Microstore (source)", "Type", "Se porte", "Prix public",
            "Accroche", "Détails", "Matière", "Coloris", "Collections (tags)", "À vérifier", "OK / corrections de Loïc"]
    ws.append(cols)
    for fi in fiches:
        verif = (["dimensions"] if "compléter" in dimensions(fi["ref"]) else []) + (["mot interdit : " + ", ".join(fi["alertes"])] if fi["alertes"] else [])
        if fi["nom"].lower() != fi["nom_source"].lower():
            verif.append("titre corrigé")
        ws.append([fi["ref"], fi["titre"], fi["nom_source"], fi["type"], fi["porte"],
                   float(fi["prix"]), fi["accroche"], fi["details"], fi["matiere"], ", ".join(fi["couleurs"]),
                   ", ".join(t for t in fi["tags"] if not t.startswith("Couleur_") and t not in ("Mandoline",)),
                   " ; ".join(verif), ""])
    entete = PatternFill("solid", fgColor="2B1A14")
    for c in ws[1]:
        c.font = Font(bold=True, color="F6EEE3")
        c.fill = entete
    largeurs = [10, 42, 42, 16, 13, 11, 55, 70, 34, 40, 34, 22, 28]
    for i, l in enumerate(largeurs):
        ws.column_dimensions[chr(65 + i)].width = l
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[5].number_format = '#,##0.00 "€"'
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = ws.dimensions
    e = wb.create_sheet("Non retenus")
    e.append(["Référence", "Nom Microstore", "Raison"])
    for r, n, raison in ecartes:
        e.append([r, n, raison])
    e.column_dimensions["B"].width = 60
    e.column_dimensions["C"].width = 40
    wb.save(chemin)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--entree", default=str(ICI / "catalogue-synthe-hiver-2026.txt"))
    a.add_argument("--coef", type=float, default=4.0)
    a.add_argument("--refs", help="sélection de références séparées par des virgules")
    a.add_argument("--sortie", default=str(ICI))
    args = a.parse_args()
    produits = lire(args.entree)
    if args.refs:
        voulues = {r.strip() for r in args.refs.split(",")}
        produits = [p for p in produits if p["ref"] in voulues]
    fiches, ecartes = [], []
    for p in produits:
        if not p["couleurs"]:
            ecartes.append((p["ref"], p["nom_source"], "aucune couleur en stock dans Microstore"))
            continue
        fiches.append(fiche(p, args.coef))
    sortie = Path(args.sortie)
    ecrire_csv(fiches, sortie / "shopify-fiches-produits.csv")
    ecrire_xlsx(fiches, ecartes, sortie / "fiches-produits-relecture.xlsx")
    alertes = [f for f in fiches if f["alertes"]]
    print(f"{len(fiches)} fiches, {sum(len(f['couleurs']) for f in fiches)} variantes ; {len(ecartes)} références sans stock écartées")
    for f in alertes:
        print("ALERTE", f["ref"], f["alertes"], file=sys.stderr)


if __name__ == "__main__":
    main()
