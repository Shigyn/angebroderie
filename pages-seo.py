# ANGE Broderie : genere les pages SEO a partir de index.html (en-tete, pied et sections reutilises),
# plus sitemap.xml, robots.txt et 404.html.
# Usage : python -I pages-seo.py   (relancer apres toute modification de index.html)
import io, json, os, re

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://shigyn.github.io/angebroderie/'
DOSSIER = '/angebroderie/'      # chemin du site sur GitHub Pages (pour la page 404)
APERCU = True                   # False a la mise en ligne : robots.txt ouvert

# Ancres de l'accueil qui deviennent des pages dediees
MENU = {'#broderie': 'broderie/', '#impression': 'impression/', '#pour-qui': 'clubs-entreprises/'}
# Ancres qui restent sur l'accueil (depuis une sous-page : ../#ancre)
ANCRES_ACCUEIL = ('#technique', '#realisations', '#agenda', '#contact')
ETIQUETTE = 'note-main'
CTA = '<a class="bouton bouton-rose" href="tel:+33667440971">Demander un devis : 06 67 44 09 71</a>'
BOUTON_404 = 'bouton bouton-rose'

FAQ_BRODERIE = [
    ('Peut-on faire broder une seule pièce ?', 'Oui, ANGE Broderie brode dès une pièce : un prénom sur un plaid, un logo sur une casquette ou un cadeau unique.'),
    ('Mon logo doit-il être dans un format spécial ?', 'Non : une simple photo ou un fichier suffit. Le logo est numérisé point par point pour la broderie, et vous validez le rendu avant la production.'),
    ('La broderie résiste-t-elle aux lavages ?', 'Oui, c’est la technique la plus durable : idéale pour les tenues de travail et les vêtements lavés souvent.'),
    ('Sur quels supports peut-on broder ?', 'Polos, sweats, vestes, casquettes, bonnets, serviettes, plaids, sacs : sur la plupart des textiles.'),
]
FAQ_IMPRESSION = [
    ('Quelle différence entre DTF et DTG ?', 'Le DTG imprime directement dans le coton, avec un toucher doux, idéal pour les photos. Le DTF est un transfert pressé à chaud, plus polyvalent selon les tissus et très net pour les logos.'),
    ('Peut-on imprimer une photo sur un tee-shirt ?', 'Oui, en DTG ou en DTF : les couleurs et les dégradés sont reproduits fidèlement.'),
    ('Qu’est-ce que l’impression UV ?', 'Une impression directe sur des objets rigides (gourdes, mugs, coques, plaques) : l’encre sèche sous la lumière UV et garde un léger relief.'),
    ('Y a-t-il un minimum de commande ?', 'Non, l’impression se fait dès une pièce. Le prix unitaire baisse avec la quantité.'),
]
FAQ_PROS = [
    ('Équipez-vous les clubs sportifs ?', 'Oui : maillots, tee-shirts d’équipe, sweats et casquettes au logo du club, avec prénoms ou numéros si besoin.'),
    ('Faites-vous des tenues de travail au logo de l’entreprise ?', 'Oui : polos, vestes, blouses brodés, ou imprimés pour les grands formats. Votre logo est gardé pour les réassorts.'),
    ('Quel délai pour une commande de club ou d’entreprise ?', 'Il dépend des quantités et des articles : le délai est donné avec le devis. Prévoyez un peu plus pour les grosses séries.'),
    ('Comment obtenir un devis ?', 'Indiquez les articles, les quantités, les tailles et envoyez votre logo par e-mail ou par téléphone : le devis est gratuit.'),
]

PAGES = [
    dict(chemin='broderie/', titre='Broderie personnalisée et logo brodé dans le Calvados | ANGE Broderie',
         description='Broderie de logo sur polos, casquettes, sweats et tenues de travail à Montchamp (Calvados). Numérisation de logo incluse, dès une pièce, devis gratuit.',
         sur='broderie', h1='Broderie personnalisée et logo brodé',
         intro='Votre logo, un prénom ou un dessin brodé point par point sur vos vêtements et accessoires. La numérisation de votre logo est faite à l’atelier, et vous validez le rendu avant la production.',
         blocs=[('section', 'broderie', None), ('section', 'realisations', None)], faq=FAQ_BRODERIE, fil='Broderie'),
    dict(chemin='impression/', titre='Impression DTF, DTG et UV sur textile et objets, Calvados | ANGE Broderie',
         description='Impression DTF, DTG et UV à Montchamp (Calvados) : tee-shirts, sweats, tote bags, gourdes et mugs personnalisés, photos et couleurs illimitées, dès une pièce.',
         sur='impression', h1='Impression DTF, DTG et UV',
         intro='Photos, dégradés, grands visuels : trois techniques d’impression pour personnaliser vos textiles et vos objets, en couleurs illimitées et dès une seule pièce.',
         blocs=[('section', 'impression', None), ('section', 'technique', None)], faq=FAQ_IMPRESSION, fil='Impression'),
    dict(chemin='clubs-entreprises/', titre='Tenues de club et vêtements d’entreprise personnalisés, Calvados | ANGE Broderie',
         description='Maillots de club, sweats d’équipe, polos et tenues de travail au logo de votre entreprise ou association, brodés ou imprimés à Montchamp (Calvados). Devis gratuit.',
         sur='clubs & pros', h1='Tenues de club et vêtements d’entreprise',
         intro='Clubs sportifs, associations, artisans et entreprises du Bocage : vos tenues et vos objets à votre logo, brodés ou imprimés, en petite ou grande série.',
         blocs=[('section', 'pour-qui', None), ('section', 'contact', None)], faq=FAQ_PROS, fil='Clubs et entreprises'),
]

NL = '\n'

# ------------------------------------------------------------------ outils
def element(html, tag, ident):
    m = re.search(r'<%s\b[^>]*\bid="%s"[^>]*>' % (tag, re.escape(ident)), html)
    if not m:
        raise SystemExit('introuvable : %s#%s' % (tag, ident))
    pos, prof = m.end(), 1
    motif = re.compile(r'<(/?)%s\b' % tag)
    while prof:
        n = motif.search(html, pos)
        prof += -1 if n.group(1) else 1
        pos = n.end()
    return html[m.start():html.index('>', pos) + 1]

def pages_cibles():
    return set(v.split('#')[0] for v in MENU.values())

def reecrire_liens(bloc, prefixe):
    """Ancres devenues pages -> prefixe + page ; pages deja relatives -> prefixe + page ; ancres de l'accueil -> prefixe + ancre."""
    for ancre, page in MENU.items():
        bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, page))
    if prefixe:
        for page in pages_cibles():
            bloc = re.sub(r'href="(?!\.\./|https?:)%s' % re.escape(page), 'href="%s%s' % (prefixe, page), bloc)
        for ancre in ANCRES_ACCUEIL:
            bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, ancre))
        bloc = bloc.replace('href="#haut"', 'href="%s"' % prefixe)
    return bloc

def faq_html(faq):
    items = (NL + '      ').join('<details class="revele"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('  <section class="faq">' + NL + '    <h2 class="faq-titre revele">Questions fréquentes</h2>' + NL
            + '    <div class="faq-liste">' + NL + '      ' + items + NL + '    </div>' + NL + '  </section>')

def jsonld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)

def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    io.open(chemin, 'w', encoding='utf-8', newline='').write(texte)

# ------------------------------------------------------------------ accueil
src = io.open(os.path.join(ICI, 'index.html'), encoding='utf-8').read()
tete = src[src.index('<header class="tete"'):src.index('</header>') + 9]
accueil = src.replace(tete, reecrire_liens(tete, ''))
if 'rel="canonical"' not in accueil:
    accueil = accueil.replace('<meta name="description"', '<link rel="canonical" href="%s">' % SITE + NL + '<meta name="description"', 1)
ecrire(os.path.join(ICI, 'index.html'), accueil)
src = accueil

head = src[:src.index('</head>')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
head = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', head)
corps_debut = src[src.index('<body>'):src.index('<main id="haut">')]
corps_fin = src[src.index('</main>'):]

def entete_page(titre, description, canonical, prefixe_css):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % titre, h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % description, h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % titre, h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % description, h)
    if canonical:
        h = h.replace('<meta name="description"', '<link rel="canonical" href="%s">' % canonical + NL + '<meta name="description"', 1)
    return re.sub(r'href="style\.css', 'href="%sstyle.css' % prefixe_css, h)

# ------------------------------------------------------------------ sous-pages
for p in PAGES:
    r = '../'
    h = entete_page(p['titre'], p['description'], SITE + p['chemin'], r)
    ld = [
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': p['fil'], 'item': SITE + p['chemin']}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]},
    ]
    h += NL.join(jsonld(o) for o in ld) + NL

    debut = reecrire_liens(corps_debut, r)
    actuelle = 'href="%s%s"' % (r, p['chemin'])
    debut = debut.replace(actuelle, actuelle + ' aria-current="page"', 1)

    blocs = []
    for tag, ident, enveloppe in p['blocs']:
        b = element(src, tag, ident)
        b = ('  <section class="%s">' % enveloppe + NL + '    ' + b + NL + '  </section>') if enveloppe else '  ' + b
        blocs.append(reecrire_liens(b, r))

    entete = ('  <nav class="ariane" aria-label="Fil d’Ariane"><a href="%s">Accueil</a><span aria-current="page">%s</span></nav>' % (r, p['fil']) + NL
              + '  <header class="page-entete">' + NL
              + '    <p class="%s">%s</p>' % (ETIQUETTE, p['sur']) + NL
              + '    <h1>%s</h1>' % p['h1'] + NL
              + '    <p>%s</p>' % p['intro'] + NL
              + '    ' + CTA + NL + '  </header>')
    fin = corps_fin.replace('src="app.js', 'src="%sapp.js' % r)
    html = (h + '</head>' + NL + debut + '<main id="haut">' + NL + entete + NL + NL
            + (NL + NL).join(blocs) + NL + NL + faq_html(p['faq']) + NL + fin)
    ecrire(os.path.join(ICI, p['chemin'], 'index.html'), html)

# ------------------------------------------------------------------ sitemap, robots, 404
urls = [SITE] + [SITE + p['chemin'] for p in PAGES]
ecrire(os.path.join(ICI, 'sitemap.xml'),
       '<?xml version="1.0" encoding="UTF-8"?>' + NL + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + NL
       + NL.join('  <url><loc>%s</loc></url>' % u for u in urls) + NL + '</urlset>' + NL)

robots = ('# Apercu : site cache aux moteurs. A la mise en ligne, mettre APERCU = False dans pages-seo.py.' + NL
          + 'User-agent: *' + NL + 'Disallow: /' + NL) if APERCU else ('User-agent: *' + NL + 'Allow: /' + NL)
ecrire(os.path.join(ICI, 'robots.txt'), robots + NL + 'Sitemap: %ssitemap.xml' % SITE + NL)

h404 = entete_page('Page introuvable | ' + re.search(r'<title>(.*?)</title>', head).group(1).split(' : ')[0],
                   'Cette page n’existe pas ou a changé d’adresse.', None, DOSSIER)
if '<meta name="robots"' not in h404:
    h404 = h404.replace('<title>', '<meta name="robots" content="noindex">' + NL + '<title>', 1)
debut404 = reecrire_liens(corps_debut, DOSSIER)
html404 = (h404 + '</head>' + NL + debut404 + '<main id="haut">' + NL
           + '  <header class="page-entete page-404">' + NL
           + '    <p class="%s">Erreur 404</p>' % ETIQUETTE + NL
           + '    <h1>Cette page n’existe pas</h1>' + NL
           + '    <p>Le lien est peut-être ancien, ou la page a changé d’adresse.</p>' + NL
           + '    <a class="%s" href="%s">Revenir à l’accueil</a>' % (BOUTON_404, DOSSIER) + NL
           + '  </header>' + NL + corps_fin.replace('src="app.js', 'src="%sapp.js' % DOSSIER))
ecrire(os.path.join(ICI, '404.html'), html404)
print('%d pages + accueil, sitemap.xml, robots.txt, 404.html' % len(PAGES))
