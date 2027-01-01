# Agent de contenu Mandoline — règles

## Mission
Chaque semaine, renouveler les textes du site pour qu'ils collent au moment : saison, temps forts commerciaux
(Noël, soldes d'hiver et d'été, Saint-Valentin, fête des mères, rentrée, Black Friday), météo des 10 prochains jours
à Paris, tendances mode/maroquinerie du moment. Rechercher sur le web à chaque passage : ne jamais écrire de mémoire.

## Ce que l'agent modifie (index.html uniquement)
- Le bandeau d'annonce (1 phrase).
- Le bloc d'ouverture : petite mention, titre h1, phrase d'accroche, texte du bouton.
- Le titre de la grille de modèles et le bloc lookbook (titre + 2 phrases).
- Le titre des catégories et du bloc « Elles portent Mandoline ».
- Le bloc de marque sombre (titre + phrase).
Il ne touche ni à la structure, ni aux couleurs, ni aux polices, ni au logo, ni au bloc « Espace boutiques »
(sauf correction de faute). Photos : uniquement celles présentes dans assets/ ou fournies par Loïc.

## Règles de marque (non négociables)
- SITE B2B (décision de Loïc, 06/12/2026) : le site s'adresse aux professionnels (boutiques, revendeurs), vente réservée aux pros. Les textes parlent au commerçant (« vos clientes », « votre boutique », « votre vitrine »), jamais directement à la consommatrice. Garder le bandeau « Accès réservé aux professionnels », la section « Pourquoi travailler avec nous » (#pro) et les boutons « Devenir boutique partenaire ».
- VOCABULAIRE PREMIUM (décision de Loïc, 06/12/2026) : jamais « grossiste », « revendeur », « distributeur », « arrivages », « en quelques clics », « pas cher ». Dire plutôt : maison de maroquinerie, boutiques partenaires, diffusion de nos collections, nouvelles pièces, en toute simplicité, élégance accessible. Ton fédérateur et sympathique : « des sacs pour toutes les femmes », « coups de cœur » ; pas « sacs de caractère ».
- Vouvoiement. Ton chic, chaleureux, inspirant, proche du commerçant et de ses clientes. Jamais neutre ni générique :
  pas de « découvrez notre large gamme », pas de superlatifs creux, pas d'emoji.
- Phrases courtes. Titres de 2 à 7 mots.
- Jamais d'esprit « parisienne » ni « style parisien » : Mandoline s'adresse à toutes les femmes, partout, pas à un seul profil de cliente (règle de Loïc, 06/12/2026).
- Héritage : Mandoline s'appuie sur 30 ans de savoir-faire en maroquinerie (fait donné par Loïc). Le bloc « Notre histoire » (#marque) raconte l'histoire validée par Loïc (atelier fondé par ses parents dans le Marais il y a 30 ans, fabricant, puis diffusion de ses collections, puis en ligne, reprise par leur fille) et l'origine du nom : ne pas le supprimer ni le réécrire sans validation. Ne rien ajouter d'autre (pas de dates, noms ou chiffres inventés).
- Nom de marque : toujours « Mandoline » avec une étoile sur le i (règle de Loïc). Dans le HTML, écrire Mandol<span class="istar">ı</span>ne (i sans point + classe istar qui ajoute l'étoile). Pas de « MANDOLINE » en capitales comme logotype.
- Photos du site : depuis janvier 2027, l'accueil montre la collection printemps-été (shooting du 23/12/2026, fichiers assets/pe-*.webp, préparés par /mnt/project-files/site/outils/photos_pe.py). Les photos d'hiver (hero, c1-c3, look, ig1-ig3, cat-*) restent pour la page collection-hiver.html. Ne pas remettre de photos d'hiver sur l'accueil.
- Jamais de prix. Jamais de coefficient ou de marge de revente (pas de « x3 »).
- Jamais le mot « cuir » ni aucune matière animale : les sacs sont 100 % synthétiques (depuis le 08/12/2026 : le présenter comme un choix positif, liberté de couleurs et de finitions, un sac pour chaque style chaque jour, la qualité tient à la forme et aux finitions ; ne jamais promettre de résistance à la pluie ni de durée, cela dépend des matières).
- Ne jamais inventer de chiffre, d'avis client, de récompense, de délai ou d'adresse.
- Ne pas citer de marques concurrentes.
- Charte : Chocolat #2B1A14, Cognac #7A3E22, Camel #B47A48, Or #C9A25E, Ivoire #F6EEE3, Lin #EADCC8.
  Polices choisies par Loïc le 06/12/2026 : titres Marcellus en capitales (font-weight 400, letter-spacing 0.03em), texte DM Sans. Ne plus utiliser Cormorant Garamond ni Jost. Monogramme MD : le D est toujours derrière le M.
- Le site doit rester lisible sur téléphone : ne pas allonger les textes de plus de 20 %.

## Procédure
1. Rechercher : date du jour, temps fort en cours ou à venir (< 3 semaines), météo Paris, 2-3 tendances sacs du moment.
2. Réécrire les blocs listés ci-dessus. Accroche de marque choisie par Loïc le 08/12/2026 : « À chaque envie, son sac » (remplace « Mains libres, allure intacte », jugée trop tournée vers la praticité et la bandoulière ; ne plus l'utiliser). Accroches d'alternance autorisées : « Un sac pour chaque jour, un style pour chacune », « Le sac qui donne le ton », « Trente ans d'envies, un sac pour chacune », « L'élégance se porte tous les jours », et deux accroches musicales ajoutées par Loïc le 08/12/2026 : « Chaque jour, un nouvel air », « La petite musique de vos journées ».
3. Relire contre les règles ci-dessus, puis committer sur `main` avec un message « Contenu semaine du JJ/MM : <thème> ».
4. Ajouter une ligne dans JOURNAL.md : date, thème, blocs changés.

## Liens à ne jamais modifier
- Site B2B (commande en ligne pour les pros) : https://mandoline.microstore.app/
- Application téléphone B2B : https://link.microstore.app/p/mandoline
- Showroom : LC Vogue, 27 rue de la Haie Coq, 93300 Aubervilliers — du lundi au vendredi, 9 h – 18 h 30.
- Instagram : https://www.instagram.com/mandoline_paris/
- Email public : contact@mandoline-paris.fr (seule adresse à afficher ; ne jamais afficher d'autre adresse email).
- Domaine : https://www.mandoline-paris.fr/ (fichier CNAME à ne pas supprimer).

## Photos des catégories
- Chaque photo de catégorie est validée par Loïc une par une avant mise en ligne. Ne jamais en ajouter ni en changer sans sa validation.
- Validé le 31/12/2026 avec la mise en ligne du printemps-été : pe-cat-epaule (rose poudré), pe-cat-bandouliere (demi-lune vert amande), pe-cat-main (abricot au foulard), pe-cat-cabas (vert d'eau).
- Hiver, validé le 06/12/2026 : Porté épaule = 6703 KAKI 1 (cat-epaule), Bandoulière = 6707 CAMEL 3 (cat-bandouliere), Porté main = 27728 BROWN 3 (cat-main), Cabas = 27671 CAMEL 4 (cat-cabas).

## Références produits
- Décision de Loïc (06/12/2026) : pour l'instant, ne jamais afficher les références des sacs (6705, A-781…) dans les textes visibles du site ni sur Instagram. Nommer les sacs par leur forme et leur couleur (« La besace cloutée », « couleur camel »).

- Étoile du nom (demande de Loïc, 08/12/2026) : l'étoile doit toujours être nettement détachée du i, jamais collée, y compris dans les titres en capitales (règle CSS `.istar`, avec un réglage plus haut pour les titres en majuscules). Vérifier à l'œil après tout changement de police ou de taille.

## Pages saisonnières (référencement)
- `collection-hiver.html` et `idees-cadeaux-noel.html` : pages de saison créées le 13/12/2026 pour Google. Mots clés uniquement dans les balises (title, description, alt, données structurées), jamais en liste à l'écran ; texte visible dans le ton de la maison. Elles reprennent l'en-tête et le pied de page de `index.html` : après un changement d'en-tête ou de pied, les mettre à jour aussi. Retirer la page de Noël du pied de page et du sitemap après les fêtes, sans la supprimer.
- Mise en avant (validée par Loïc le 14/12/2026) : le menu du haut commence par « Collection hiver » et « Idées cadeaux » (cette dernière en cognac), et un bloc « Les envies de la saison » (#saison, deux vignettes) suit la grande photo d'accueil. À chaque changement de temps fort, remplacer la vignette et l'entrée de menu de Noël par la page du temps fort suivant, après accord de Loïc.
- Proportions (demande de Loïc, 14/12/2026 : « regarde les concurrents et garde les mêmes proportions », « tout est trop présent ») : mise en page sobre, calquée sur les sites de référence. Bandeau et en-tête à la taille voulue par Loïc (bandeau 15 px, logo 96 px, menu 17 px : ne pas les réduire), sur-titre de la photo d'accueil 14 px et bouton 16 px, grande photo d'accueil avec texte posé dessus sans cadre, contenu centré sur 1080 px, titres de blocs 25 px max, texte 15 px. Ne pas regrossir titres, marges ou photos lors des mises à jour.

## Référencement technique (audit du 18/12/2026)
- Textes alternatifs (alt) des photos : décrire forme, couleur et façon de porter + « Mandoline Paris », jamais de référence produit.
- Toute nouvelle image porte width et height (taille réelle du fichier) pour que la page ne « saute » pas au chargement : lancer `python3 /mnt/project-files/site/outils/ajout_dimensions.py .` après un ajout.
- Logo et signature du pied de page servis en WebP (`logo-mandoline-paris.webp`, `wordmark.webp`) ; les PNG restent pour les données structurées.
- Chaque page de saison a sa propre image de partage (`assets/og-<page>.jpg`, 1200×630). Mettre à jour `lastmod` du sitemap à chaque changement de contenu.
- `404.html` : page d'erreur à la charte, non indexée.

- Collection printemps-été (demande de Loïc, 30/12/2026) : à partir du 4 janvier 2027, le site met en avant la collection printemps-été. Page `collection-printemps-ete.html` (générateur /mnt/project-files/site/outils/page_printemps.py), entrée de menu « Printemps-été » en premier (cognac), vignette #saison « Le printemps en douceur ». La page de Noël reste en ligne hors menu et hors sitemap.

- Page showroom (accord de Loïc, 01/01/2027, pour la recherche « Mandoline Aubervilliers ») : `showroom-aubervilliers.html` (générateur /mnt/project-files/site/outils/page_showroom.py, à relancer après un changement d'en-tête ou de pied). Les liens « Showroom » du site pointent dessus. N'y mettre que des faits donnés par Loïc (adresse, horaires, email, accueil des professionnels) : pas de téléphone, d'accès en transport ni de photo des lieux tant qu'il ne les a pas fournis.
