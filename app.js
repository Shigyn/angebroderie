/* ANGE Broderie — apercu LocWeb : menu, revelations, choix de la technique selon le support, demande de devis par e-mail. */
(function () {
  document.documentElement.classList.add('js');
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var MAIL = 'ange.broderie@hotmail.com';
  var u = function (id, w) { return 'https://images.unsplash.com/' + id + '?w=' + (w || 900) + '&q=72&auto=format&fit=crop'; };

  // Support -> technique conseillee.
  var S = [
    { support: 'Tee-shirt', tech: 'DTG ou DTF', img: 'photo-1489987707025-afc232f7ea0f', texte: 'Pour une photo ou un dessin plein de couleurs sur coton, le DTG donne un toucher doux. Pour un logo net ou un tissu synthétique, le DTF est plus polyvalent.', points: ['Dès une pièce', 'Couleurs illimitées', 'Devant, dos, manches'] },
    { support: 'Sweat / hoodie', tech: 'Broderie ou DTF', img: 'photo-1609873814058-a8928924184a', texte: 'Un petit logo brodé côté cœur pour un rendu chic et durable, et un grand visuel en DTF au dos. Les deux se combinent très bien.', points: ['Logo cœur brodé', 'Grand visuel au dos', 'Tenue aux lavages'] },
    { support: 'Casquette', tech: 'Broderie', img: 'photo-1604532057336-2c4a09f71330', texte: 'La broderie est la référence pour les casquettes et les bonnets : relief, tenue dans le temps et rendu professionnel.', points: ['Face avant ou côté', 'Relief et finition nette', 'Idéal pour les équipes'] },
    { support: 'Tenue de travail', tech: 'Broderie', img: 'photo-1557462987-dd1c191266f0', texte: 'Polos, vestes et blouses passent souvent en machine : la broderie résiste aux lavages répétés et donne une image soignée de votre entreprise.', points: ['Logo d’entreprise', 'Résiste aux lavages', 'Réassort facile'] },
    { support: 'Objet', tech: 'Impression UV', img: 'photo-1594867785489-0a3f55e779a1', texte: 'Gourdes, mugs, coques, plaques, stylos : l’impression UV se pose directement sur l’objet rigide, avec des couleurs vives et un léger relief.', points: ['Objets rigides', 'Cadeaux et goodies', 'Petites séries'] },
    { support: 'Sac / tote bag', tech: 'DTF', img: 'photo-1764069414760-8dcdd047b445', texte: 'Le DTF tient bien sur la toile des sacs et des tote bags, avec des détails fins et des couleurs franches.', points: ['Toile et coton épais', 'Détails fins', 'Parfait pour les événements'] }
  ];
  var zone = $('[data-supports]');
  if (zone) {
  zone.innerHTML = S.map(function (s, i) { return '<button type="button" role="tab" data-i="' + i + '" aria-selected="' + (i === 0) + '">' + s.support + '</button>'; }).join('');
  function montrer(i) {
    var s = S[i];
    $('[data-c-img]').src = u(s.img, 900); $('[data-c-img]').alt = s.support + ' personnalisé';
    $('[data-c-pour]').textContent = 'Pour : ' + s.support.toLowerCase();
    $('[data-c-tech]').textContent = s.tech;
    $('[data-c-texte]').textContent = s.texte;
    $('[data-c-points]').innerHTML = s.points.map(function (p) { return '<li>' + p + '</li>'; }).join('');
    $('[data-c-lien]').textContent = 'Demander un devis';
    var sel = $('[name=support]', $('[data-formulaire]'));
    $('[data-c-lien]').onclick = function () { Array.prototype.forEach.call(sel.options, function (o, k) { if (o.text.toLowerCase().indexOf(s.support.split(' ')[0].toLowerCase()) === 0) sel.selectedIndex = k; }); };
    $$('button', zone).forEach(function (b) { b.setAttribute('aria-selected', b.getAttribute('data-i') == i); });
  }
  zone.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) montrer(+b.getAttribute('data-i')); });
  montrer(0);
  }

  // Devis : ouvre la messagerie avec la demande remplie.
  var form = $('[data-formulaire]'), note = $('[data-note]');
  if (form) form.addEventListener('submit', function (e) {
    e.preventDefault();
    var nom = form.nom.value.trim(), projet = form.projet.value.trim();
    $$('.champ', form).forEach(function (c) { c.classList.remove('erreur'); });
    if (!nom || !projet) {
      if (!nom) form.nom.closest('.champ').classList.add('erreur');
      if (!projet) form.projet.closest('.champ').classList.add('erreur');
      note.textContent = 'Indiquez votre nom et décrivez votre projet.'; note.classList.add('alerte'); return;
    }
    note.classList.remove('alerte'); note.textContent = 'Votre messagerie s’ouvre : pensez à joindre votre logo.';
    var corps = 'Bonjour,\n\nJe souhaite un devis.\nSupport : ' + form.support.value + '\nQuantité : ' + (form.quantite.value || 'à définir') + '\nProjet : ' + projet + '\n\n' + nom;
    location.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent('Demande de devis : ' + form.support.value) + '&body=' + encodeURIComponent(corps);
  });

  // En-tete et menu mobile.
  var tete = $('[data-tete]'), burger = $('[data-burger]'), menu = $('[data-menu]');
  function hauteur() { document.documentElement.style.setProperty('--haut-tete', tete.getBoundingClientRect().bottom + 'px'); }
  addEventListener('scroll', function () { tete.classList.toggle('colle', scrollY > 10); hauteur(); }, { passive: true });
  addEventListener('resize', hauteur); hauteur();
  burger.addEventListener('click', function () { hauteur(); var o = menu.classList.toggle('ouvert'); burger.setAttribute('aria-expanded', o); });
  $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { menu.classList.remove('ouvert'); burger.setAttribute('aria-expanded', 'false'); }); });

  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('vu'); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('.revele').forEach(function (el, i) { el.style.transitionDelay = (i % 4) * 70 + 'ms'; io.observe(el); });
  } else $$('.revele').forEach(function (el) { el.classList.add('vu'); });
})();
