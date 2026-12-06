#!/usr/bin/env python3
"""Convertit un onglet du Google Sheet « MICROSTORE AJOUT PRODUITS » en CSV d'import Shopify.

Usage :
  1. Dans Google Sheets, ouvrir l'onglet (ex. SYNTHE HIVER 2026) puis
     Fichier > Télécharger > Valeurs séparées par des virgules (.csv).
  2. python3 microstore_vers_shopify.py "SYNTHE HIVER 2026.csv" shopify-produits.csv [--coef 3.5] [--photos photos.csv]

Ce que fait le script :
  - un produit Shopify par référence, une variante par couleur (option « Couleur ») ;
  - ignore la ligne « TOUTES LES COULEURS » et les couleurs dont le stock Microstore vaut 0 ;
  - écarte tout ce qui n'est pas Mandoline grand public : composition ou catégorie « cuir »,
    emballages, chaussettes ;
  - prix public = prix de gros x coef (3,5 décidé par Loïc le 06/12/2026), arrondi au ,90 le plus proche (à valider par Loïc) ;
  - le prix d'achat (colonne « Prix d'achat ») part dans « Cost per item » (coût, jamais affiché) ;
  - dimensions : reprises d'une colonne « Dimensions » si elle existe dans l'onglet ;
  - vente à la commande : stock non suivi dans Shopify (décision de Loïc, 06/12/2026) ;
  - tous les produits sont créés en brouillon (Status = draft), non publiés ;
  - types, tags et collections suivant la structure de boutique (voir README.md) ;
  - photos : si --photos est fourni (colonnes reference,url,alt), les URLs publiques sont ajoutées.

Aucune dépendance : Python 3 standard.
"""
import argparse
import csv
import re
import sys
import unicodedata

COULEURS = {
    "BLACK": "Noir", "WHITE": "Blanc", "BEIGE": "Beige", "CAMEL": "Camel", "TAUPE": "Taupe",
    "S.TAUPE": "Taupe", "MOKA": "Moka", "COFFEE": "Café", "BROWN": "Marron", "PRUNE": "Prune",
    "KAKI": "Kaki", "NAVY": "Marine", "BLUE": "Bleu", "BLEU ROI": "Bleu roi",
    "BLEU ELECTRIQUE": "Bleu électrique", "CIEL": "Bleu ciel", "JEAN": "Jean", "AQUA": "Aqua",
    "TURQUOISE": "Turquoise", "CANARD": "Bleu canard", "PETROLE": "Bleu pétrole",
    "GREEN": "Vert", "L.GREEN": "Vert clair", "POMME": "Vert pomme", "EMERAUDE": "Émeraude",
    "FORET": "Vert forêt", "OLIVE": "Olive", "GRIS VERT": "Gris vert", "GREY": "Gris",
    "RED": "Rouge", "BRIQUE": "Brique", "CORAIL": "Corail", "ORANGE": "Orange",
    "MANDARINE": "Mandarine", "YELLOW": "Jaune", "PINK": "Rose", "FUCHSIA": "Fuchsia",
    "PARME": "Parme", "VIOLET": "Violet", "VIOLINE": "Violine", "GOLD": "Doré",
    "SILVER": "Argenté", "SILVER MAT": "Argenté mat", "PLATINE": "Platine",
    "CHAMPAGNE": "Champagne", "BRONZE": "Bronze", "GUN": "Gris acier", "METALLIC": "Métallisé",
    "MIX": "Multicolore", "MULTI V": "Multicolore", "BEIGE/GOLD": "Beige et doré",
    "TAUPE/GOLD": "Taupe et doré",
}

# Catégorie Microstore -> Type Shopify (None = produit écarté de la boutique B2C)
TYPES = {
    "LES SACS À MAIN": "Sac", "LES SACS BANANES": "Sac banane", "LES BESACES": "Besace",
    "LES PORTE-FEUILLES": "Portefeuille", "LES POCHETTES": "Pochette",
    "LES POCHETTES TÉLÉPHONE": "Pochette téléphone", "LES SACS DE VOYAGE 48H": "Sac de voyage",
    "LES SACS A DOS": "Sac à dos", "LES SACS DE PLAGE": "Sac de plage",
    "LES BANDOULIERES DE SAC": "Bandoulière de sac", "LES FORMATS A4": "Sac format A4",
    "LES ORGANISATEURS DE SAC": "Organisateur de sac",
    "LES POCHETTES DE CÉRÉMONIE": "Pochette de soirée", "LES SACS EN JEAN": "Sac",
    "LES NOUVEAUTES DE LA RENTREE": "Sac",
    "LES SACS EN CUIR": None, "LA PETITE MARO EN CUIR": None, "LES BANANES EN CUIR": None,
    "EMBALLAGES": None, '"DROLES DE CHAUSSETTES"': None, "DROLES DE CHAUSSETTES": None,
}

# Collection « Petite maroquinerie » pour ces types
PETITE_MARO = {"Portefeuille", "Pochette téléphone", "Bandoulière de sac", "Organisateur de sac"}

# Façon de porter, déduite du nom (ordre = priorité)
PORTES = [
    (r"cabas|shopping|tote", "Cabas"),
    (r"bandouli|besace|banane|crossbody", "Bandoulière"),
    (r"baguette|porté main|poignée|top handle|minaudi", "Porté main"),
    (r"épaule|hobo|seau", "Porté épaule"),
]

THEMES = {
    "LES SACS TRESSES": "Tressé", "Sacs velours": "Velours", "SACS FORMAT A4": "Format A4",
    "IMPRIMES ANIMAL": "Imprimé animal", "MATIERE MOUMOUTE ET DOUDOUNE": "Matières douces",
    "DOUBLES SACS": "Double sac", "SACS EN JEAN": "Jean", "LES TOILES DE JOUY": "Toile de Jouy",
    "LES SACS POUR L'ÉTÉ": "Été", 'LES "SUÉDINE"': "Suédine",
    "LES DOUBLES BANDOULIÈRES": "Double bandoulière", "LES SACS ÉPURÉS": "Épuré",
}

MATIERES = {
    "Synthétique": "Matière synthétique", "Suédine": "Suédine (synthétique)",
    "Nylon": "Nylon", "Velours côtelé": "Velours côtelé", "Doudoune": "Matière doudoune",
    "Moumoute": "Moumoute (synthétique)", "Jean / Coton": "Jean et coton", "Coton": "Coton",
    "Paille / Jute": "Paille et jute",
}

ACCROCHES = {
    "Cabas": "Assez grand pour toute une journée, assez beau pour le soir.",
    "Bandoulière": "Mains libres, allure intacte : il vous suit partout, sans jamais peser.",
    "Porté main": "Une ligne nette qui donne du caractère à la tenue la plus simple.",
    "Porté épaule": "Il se glisse à l'épaule et accompagne le rythme de vos journées.",
    None: "Une pièce pensée pour être portée tous les jours, et assez belle pour se l'offrir sans attendre une occasion.",
}

EN_TETES = [
    "Title", "URL handle", "Description", "Vendor", "Product category", "Type", "Tags",
    "Published on online store", "Status", "SKU", "Barcodes", "Option1 name", "Option1 value",
    "Price", "Compare-at price", "Cost per item", "Charge tax", "Inventory tracker",
    "Inventory quantity", "Continue selling when out of stock", "Weight value (grams)",
    "Weight unit for display", "Requires shipping", "Fulfillment service", "Product image URL",
    "Image position", "Image alt text", "Variant image URL", "Gift card", "SEO title",
    "SEO description",
]

# Taxonomie Shopify (catégorie standard), à ajuster si Shopify propose mieux à l'import
CATEGORIE_SHOPIFY = "Apparel & Accessories > Handbags, Wallets & Cases > Handbags"
CATEGORIE_PORTEFEUILLE = "Apparel & Accessories > Handbags, Wallets & Cases > Wallets & Money Clips"


def slug(texte):
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")


def prix(valeur):
    return float(str(valeur).replace(",", ".").strip() or 0)


def prix_public(gros, coef):
    """Prix de gros x coef, arrondi au ,90 le plus proche (ex. 45,00 -> 44,90 ; 40,50 -> 40,90)."""
    return f"{round(gros * coef + 0.10) - 0.10:.2f}"


def facon_de_porter(nom):
    n = nom.lower()
    for motif, porte in PORTES:
        if re.search(motif, n):
            return porte
    return None


def nom_propre(nom):
    nom = nom.strip()
    nom = re.sub(r"\bcuir\b", "", nom, flags=re.I)  # sécurité : jamais le mot cuir
    return re.sub(r"\s+", " ", nom)[:1].upper() + re.sub(r"\s+", " ", nom)[1:]


def description(nom, porte, matiere, couleurs, ref, dimensions=""):
    li = [f"<li>{MATIERES.get(matiere, 'Matière synthétique')}</li>",
          f"<li>Coloris : {', '.join(couleurs)}</li>",
          f"<li>Dimensions : {dimensions or '[à compléter]'}</li>",
          f"<li>Référence : {ref}</li>"]
    return (f"<p>{ACCROCHES[porte]}</p>"
            f"<ul>{''.join(li)}</ul>"
            "<p>Expédié sous 72 h ouvrées. Livraison offerte dès 50 € en France métropolitaine.</p>")


def lire(chemin):
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        lignes = list(csv.reader(f))
    for i, l in enumerate(lignes):
        if l and l[0].strip() == "Référence":
            entetes = [c.strip() for c in l]
            return [dict(zip(entetes, r)) for r in lignes[i + 1:] if r and r[0].strip()]
    sys.exit("En-tête « Référence » introuvable : est-ce bien un onglet Microstore ?")


def lire_photos(chemin):
    photos = {}
    if not chemin:
        return photos
    with open(chemin, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            photos.setdefault(r["reference"].strip(), []).append((r["url"].strip(), r.get("alt", "").strip()))
    return photos


def convertir(lignes, coef, photos):
    produits, ecartes = {}, {}
    for r in lignes:
        ref = r["Référence"].strip()
        cat = r.get("Catégorie", "").strip()
        compo = r.get("Composition matérielle", "").strip()
        type_ = TYPES.get(cat, "Sac")
        if type_ is None or "cuir" in compo.lower() or "cuir" in cat.lower():
            ecartes[ref] = cat or compo
            continue
        couleur = r.get("Couleur", "").strip().upper()
        if couleur == "TOUTES LES COULEURS" or not couleur:
            continue
        if str(r.get("Stock", "")).strip() in ("0", ""):
            continue
        p = produits.setdefault(ref, {"ref": ref, "nom": nom_propre(r.get("Nom", "")), "type": type_,
                                       "matiere": compo, "gros": prix(r.get("Prix A", 0)),
                                       "poids": r.get("Poids (en gramme)", "").strip(),
                                       "achat": r.get("Prix d'achat", "").strip(),
                                       "dimensions": r.get("Dimensions", "").strip(),
                                       "theme": r.get("Nos thèmes", "").strip(),
                                       "saison": f"{r.get('SAISON', '').strip()} {r.get('Année', '').strip()}".strip(),
                                       "code_barres": {}, "couleurs": []})
        fr = COULEURS.get(couleur, couleur.capitalize())
        if fr not in p["couleurs"]:
            p["couleurs"].append(fr)
            p["code_barres"][fr] = r.get("Code-barres", "").strip()
    return list(produits.values()), ecartes


def ecrire(produits, chemin, coef, photos):
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EN_TETES)
        w.writeheader()
        for p in produits:
            porte = facon_de_porter(p["nom"])
            handle = slug(f"{p['nom']} {p['ref']}")
            titre = f"{p['nom']} · {p['ref']}"
            tags = ["Mandoline", p["saison"].title()] + ([porte] if porte else [])
            if p["theme"] in THEMES:
                tags.append(THEMES[p["theme"]])
            if p["type"] in PETITE_MARO:
                tags.append("Petite maroquinerie")
            tags += [f"Couleur_{c}" for c in p["couleurs"]]
            cat = CATEGORIE_PORTEFEUILLE if p["type"] == "Portefeuille" else CATEGORIE_SHOPIFY
            imgs = photos.get(p["ref"], [])
            for i, couleur in enumerate(p["couleurs"]):
                ligne = {k: "" for k in EN_TETES}
                ligne.update({"URL handle": handle, "Option1 value": couleur,
                              "SKU": f"{p['ref']}-{slug(couleur).upper()}",
                              "Barcodes": p["code_barres"].get(couleur, ""),
                              "Price": prix_public(p["gros"], coef), "Cost per item": f"{prix(p['achat']):.2f}" if p["achat"] else "",
                              "Charge tax": "TRUE", "Inventory tracker": "",
                              "Inventory quantity": "", "Continue selling when out of stock": "CONTINUE",
                              "Weight value (grams)": p["poids"], "Weight unit for display": "g",
                              "Requires shipping": "TRUE", "Fulfillment service": "manual"})
                if i == 0:
                    ligne.update({"Title": titre,
                                  "Description": description(p["nom"], porte, p["matiere"], p["couleurs"], p["ref"], p["dimensions"]),
                                  "Vendor": "Mandoline", "Product category": cat, "Type": p["type"],
                                  "Tags": ", ".join(t for t in tags if t), "Published on online store": "FALSE",
                                  "Status": "draft", "Option1 name": "Couleur", "Gift card": "FALSE",
                                  "SEO title": f"{p['nom']} | Mandoline"[:70],
                                  "SEO description": f"{p['nom']} Mandoline, en {', '.join(p['couleurs']).lower()}. 30 ans de savoir-faire en maroquinerie."[:160]})
                if i < len(imgs):
                    ligne.update({"Product image URL": imgs[i][0], "Image position": str(i + 1),
                                  "Image alt text": imgs[i][1] or f"{p['nom']} Mandoline"})
                w.writerow(ligne)
            for j in range(len(p["couleurs"]), len(imgs)):  # photos en surplus
                ligne = {k: "" for k in EN_TETES}
                ligne.update({"URL handle": handle, "Product image URL": imgs[j][0],
                              "Image position": str(j + 1), "Image alt text": imgs[j][1] or f"{p['nom']} Mandoline"})
                w.writerow(ligne)


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("entree")
    a.add_argument("sortie")
    a.add_argument("--coef", type=float, default=3.5, help="coefficient prix public / prix de gros (indicatif)")
    a.add_argument("--photos", help="CSV reference,url,alt des photos hébergées")
    args = a.parse_args()
    photos = lire_photos(args.photos)
    produits, ecartes = convertir(lire(args.entree), args.coef, photos)
    ecrire(produits, args.sortie, args.coef, photos)
    nb_var = sum(len(p["couleurs"]) for p in produits)
    print(f"{len(produits)} produits, {nb_var} variantes -> {args.sortie} (brouillons)")
    if ecartes:
        print(f"{len(ecartes)} références écartées (cuir, emballages…) : {', '.join(sorted(ecartes))[:400]}")
    sans_porte = [p["ref"] for p in produits if p["type"] == "Sac" and not facon_de_porter(p["nom"])]
    if sans_porte:
        print(f"{len(sans_porte)} sacs sans façon de porter détectée (à ranger à la main) : {', '.join(sans_porte)[:400]}")


if __name__ == "__main__":
    main()
