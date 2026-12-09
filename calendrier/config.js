// Calendrier des vacances : configuration.
// La base est le projet Supabase partagé des applications du site (schéma vacances,
// calendrier/supabase/0001-calendrier.sql). La clé ci-dessous est la clé « publishable »
// du projet : elle est publique par conception (envoyée dans l'en-tête apikey).
// EN_LIGNE : true depuis l'application de vacances_0001_calendrier dans la base (20/11/2026, 15:31)
// (règle M7 : la page n'appelle que des fonctions qui existent). Tant que c'est false, les pages le disent.
// Pour installer ta copie : l'adresse et la clé publique de ton propre projet, après le schema.sql du socle
// (supabase/schema.sql) puis celui de l'application (calendrier/supabase/schema.sql).
window.CV_CONFIG = {
  SUPABASE_URL: 'https://cukahpyqkljiddmimpyi.supabase.co',
  SUPABASE_KEY: 'sb_publishable_dYwCrwaqiDOm8knczJu3Kw_5InHwyPB',
  EN_LIGNE: true,
  DEPOT: 'https://github.com/babash/Babash-NSI-SNT',
  // T298 : la durée d'un calendrier que la base accepte, en jours : 30 (vacances_0001). Passe à 35 le jour du
  // collage de vacances_0004 (une ligne, sur une petite branche), pas avant : la page propose et contrôle cette
  // durée ; la base reste juge (son message dit sa limite).
  DUREE_MAX: 30,
  // Les dates proposées par défaut à l'enseignant·e. Vacances de Noël 2026-2027 à Mayotte : du vendredi 11/12/2026
  // au lundi 11/01/2027, 32 jours (décision de l'enseignant du 8/12) ; si la durée permise est plus courte, la page
  // avance la fin et le dit. Aucune autre période n'est proposée (décision de l'enseignant du 9/12 : rien pour
  // février) : l'enseignant·e saisit ses dates à la main. Une période ne s'ajoute ici qu'avec des dates vérifiées au
  // calendrier officiel de l'académie, après accord de l'enseignant. À tenir à jour chaque année.
  VACANCES: [
    { nom: 'Vacances de Noël 2026-2027', debut: '2026-12-11', fin: '2027-01-11' }
  ]
};
