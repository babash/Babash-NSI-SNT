begin;
-- =============================================================================
--  Base unique : le catalogue du compte commun (objets d'avatar et leurs prix,
--  hauts faits et récompenses, activités reconnues) et les trophées offerts
--  Projet Supabase cukahpyqkljiddmimpyi (« Babash - applications »)
--  Nom de migration : base_unique_0010_catalogue
--  Fichier proposé : supabase/0010-catalogue.sql du dépôt du site (T132e)
-- =============================================================================
--  PROPOSITION : rien n'est appliqué. À montrer à l'enseignant (règle M4).
--  Suppose 0007 (v2.3) et 0008 appliqués (collés le 24/11).
--
--  Version 5 (24/11 : textes accordés au moteur 2.2 publié, apostrophes
--  courbes ; structure, droits et données identiques à la version 3).
--
--  En bref, pour l'enseignant :
--   1. Remplit la boutique : 146 éléments du moteur d'avatars 2.2 (sans le
--      bouchon de Mamoudzou ni la perche) : 111 objets à acheter (40 crédits,
--      100 pour le dos et les effets autour), 3 pièces libres pour tout le monde
--      (bandana, kishali sur la tête et sur les épaules), 28 objets et 4
--      compagnons qui ne s'achètent pas (9 trophées de la classe, dont la
--      bouteille percée et le dessin de Karim ; 15 objets des applications ;
--      4 objets de saison, gagnés avec 0012).
--   2. 29 hauts faits actifs (9 applications), avec ce qu'ils débloquent ;
--      aucun rang, aucune série de jours, aucune comparaison (4 autres,
--      inactifs, réservent des identifiants de la démonstration du site).
--   3. 134 activités reconnues : 109 feuilles de TD en ligne, 25 cours-quiz.
--      Les feuilles de TD déclarent elles-mêmes « feuille validée » : un·e
--      élève habile peut se donner jusqu'à 150 crédits par jour et les 3 hauts
--      faits des TD (dont le compagnon robot) sans faire les feuilles. Risque
--      accepté le 20/11, visible au journal de la classe.
--   4. Offrir un trophée de la classe à un·e élève, avec un motif court.
--      L'espace enseignant·e est ouvert à tous (décision du 24/11) : qui en
--      crée un peut offrir trophées et crédits aux comptes de ses propres
--      classes, y compris le sien ; risque accepté, visible au journal.
--   5. Données d'élèves nouvelles : le motif (texte libre de 3 à 80 caractères)
--      et l'enseignant·e qui a offert, vus par l'élève et ses enseignant·e·s,
--      jamais par ses camarades ; effacés avec le compte.
--   6. Les classes peuvent être archivées (colonne archivee, fonction
--      commun_prof_archiver_classe) ; 11 index sur les clés étrangères
--      signalées par le conseiller de performance.
--   7. Le plafond de 150 crédits par jour tient aussi pour des gains
--      simultanés (un verrou sur le compte).
--   8. Remplace 5 fonctions (même signature) : la fiche, la fusion, le gain,
--      la page d'une classe et l'ouverture de l'espace ; en ajoute 2.
--   9. Au moindre écart, le contrôle final annule tout.
--  10. Retour en arrière : 0010-catalogue-inverse.sql (refusé dès qu'un objet a
--      été acheté, gagné ou offert, ou si 0011, 0012 ou vacances_0003 sont là).
--
--  Non traité ici : les 7 colonnes regprocedure de commun.applications
--  (conseiller « types reg* ») : elles n'empêchent que la montée de version
--  majeure de Postgres par pg_upgrade. Les passer en texte demande de réécrire
--  8 fonctions de 0007 et 0008 ; à faire dans une migration à part avant toute
--  montée de version (Supabase la propose, rien ne la force).
--
--  Sources (générées, ne pas recopier à la main) :
--   - objets : scripts/catalogue_compte_commun.py elements, depuis
--     assets/equipage/catalogue.json et applis.json (moteur 2.2.0 publié, main
--     3b38348 ; sans les 3 objets d'Alien Python, inscrits par alien_0003) ;
--     apostrophes courbes (U+2019) dans tous les textes affichés ;
--   - activités : scripts/catalogue_compte_commun.py activites, depuis la
--     bibliothèque (donnees/ressources/*.json et les pages data-td, main).
-- =============================================================================

do $$
begin
  if current_user <> 'postgres' then
    raise exception 'À lancer en postgres, pas en % : arrêt, rien n''a été modifié.', current_user;
  end if;
  if to_regclass('commun.elements') is null or to_regclass('commun.classes') is null
     or to_regprocedure('public.commun_prof_classe(text, uuid)') is null then
    raise exception 'Le compte commun (0007) et les classes communes (0008) manquent : arrêt, rien n''a été modifié.';
  end if;
  if (select count(*) from commun.elements) <> 1 or exists (select 1 from commun.hauts_faits)
     or exists (select 1 from commun.activites) or exists (select 1 from commun.recompenses) then
    raise exception 'Le catalogue n''est pas vide (seul le margouillat est attendu) : arrêt, rien n''a été modifié.';
  end if;
  if to_regprocedure('public.commun_prof_offrir(text, uuid, text, text)') is not null
     or exists (select 1 from information_schema.columns where table_schema = 'commun'
                and ((table_name = 'elements_debloques' and column_name = 'motif') or (table_name = 'classes' and column_name = 'archivee'))) then
    raise exception 'La fonction commun_prof_offrir, la colonne du motif ou celle d''archivage existe déjà : arrêt, rien n''a été modifié.';
  end if;
end $$;

-- -----------------------------------------------------------------------------
-- 1. Deux colonnes : le motif d'un trophée offert, le thème d'une activité
-- -----------------------------------------------------------------------------
alter table commun.elements_debloques drop constraint elements_debloques_origine_check;
alter table commun.elements_debloques
  add constraint elements_debloques_origine_check check (origine in ('haut_fait', 'achat', 'enseignant')),
  add column motif text check (char_length(motif) between 3 and 80),
  add column enseignant_id uuid references commun.enseignants (id) on delete set null,
  add constraint elements_debloques_motif_offert check (motif is null or origine = 'enseignant');
comment on column commun.elements_debloques.origine is 'haut_fait : une récompense ; achat : acheté avec des crédits ; enseignant : un trophée offert par l''enseignant·e, avec un motif.';
comment on column commun.elements_debloques.motif is 'Pour un trophée offert : le motif court écrit par l''enseignant·e (« A remis en état les feutres de la salle »), 80 caractères au plus. Vu par l''élève et par ses enseignant·e·s, jamais par ses camarades. Effacé avec le compte. Données d''élèves : oui.';
comment on column commun.elements_debloques.enseignant_id is 'Pour un trophée offert : l''enseignant·e qui l''a offert (commun.enseignants) ; vide sinon.';

create index elements_debloques_enseignant on commun.elements_debloques (enseignant_id);

alter table commun.classes add column archivee boolean not null default false;
comment on column commun.classes.archivee is 'Vrai pour une classe archivée par l''enseignant·e (inscriptions fermées, rangée à part) ; rien n''est effacé.';

-- Les clés étrangères sans index (conseiller de performance 0001, relevé sur la base le 24/11).
create index comptes_origine on commun.comptes (origine);
create index codes_application on commun.codes (application);
create index elements_emplacement on commun.elements (emplacement);
create index hauts_faits_gagnes_haut_fait on commun.hauts_faits_gagnes (application, haut_fait);
create index elements_debloques_element on commun.elements_debloques (element_id);
create index activites_evenement on commun.activites (application, evenement);
create index xp_journal_application on commun.xp_journal (application);
create index xp_journal_enseignant on commun.xp_journal (enseignant_id);
create index classes_liens_application on commun.classes_liens (application);

alter table commun.activites add column theme text check (theme ~ '^[a-z0-9][a-z0-9.-]{1,79}$');
comment on column commun.activites.theme is 'Le thème du programme de l''activité (nsi-tle-2019.structures-de-donnees), lu dans sa fiche ; sert au haut fait « Tour du plateau » (trois thèmes différents). Vide si la fiche n''en a pas.';

-- -----------------------------------------------------------------------------
-- 2. Les objets d'avatar (générés)
-- -----------------------------------------------------------------------------
insert into commun.elements (id, emplacement, famille, nom, description, acces, prix, ordre) values
  ('tete:passoire_pensee', 'tete', 'clin', 'La passoire à lire les pensées', '', 'credits', 40, 1),
  ('tete:casque_mabawa', 'tete', 'clin', 'Le bonnet à mabawa', '', 'credits', 40, 2),
  ('tete:cornes_zebu', 'tete', 'clin', 'Le serre-tête cornes de zébu', '', 'credits', 40, 3),
  ('tete:crete_recurer', 'tete', 'clin', 'La crête à récurer', '', 'credits', 40, 4),
  ('tete:meches_vives', 'tete', 'heros', 'Mèches électriques', '', 'credits', 40, 5),
  ('tete:bandeau_noue', 'tete', 'heros', 'Bandeau noué au vent', '', 'credits', 40, 6),
  ('tete:tricorne', 'tete', 'pirate', 'Tricorne à plume', '', 'credits', 40, 7),
  ('tete:bandana', 'tete', 'pirate', 'Bandana à pois', '', 'libre', null, 8),
  ('tete:chapeau_paille', 'tete', 'pirate', 'Chapeau de pêcheur tressé', '', 'credits', 40, 9),
  ('tete:casquette_mabawa', 'tete', 'lycee', 'Casquette « PLATA O MABAWA »', '', 'credits', 40, 10),
  ('tete:ski_front', 'tete', 'lycee', 'Lunettes de ski sur le front', '', 'credits', 40, 11),
  ('tete:peigne', 'tete', 'lycee', 'Peigne planté dans les cheveux', '', 'credits', 40, 12),
  ('tete:crete_pics', 'tete', 'punk', 'Crête à pics', '', 'credits', 40, 13),
  ('tete:casque_audio', 'tete', 'punk', 'Casque audio', '', 'credits', 40, 14),
  ('tete:antennes', 'tete', 'cyber', 'Antennes à ressort', '', 'credits', 40, 15),
  ('tete:antenne_parabole', 'tete', 'cyber', 'Antenne parabole', '', 'credits', 40, 16),
  ('tete:soudure', 'tete', 'cyber', 'Lunettes de soudure', '', 'credits', 40, 17),
  ('tete:couronne_feuilles', 'tete', 'nature', 'Couronne de feuilles', '', 'credits', 40, 18),
  ('tete:couronne_fleurs', 'tete', 'nature', 'Couronne de fleurs', '', 'credits', 40, 19),
  ('tete:bonnet', 'tete', 'classique', 'Bonnet à pompon', '', 'credits', 40, 20),
  ('tete:casquette', 'tete', 'classique', 'Casquette sans marque', '', 'credits', 40, 21),
  ('tete:frontale', 'tete', 'classique', 'Lampe frontale', '', 'credits', 40, 22),
  ('tete:bandeau', 'tete', 'classique', 'Bandeau de sport', '', 'credits', 40, 23),
  ('tete:kishali_tete', 'tete', 'classique', 'Kishali sur la tête', '', 'libre', null, 24),
  ('tete:chapeau_pion', 'tete', 'applis', 'Le chapeau-pion', 'Se gagne avec un haut fait : Suis en classe des cours-quiz de trois thèmes différents du programme.', 'haut_fait', null, 25),
  ('tete:bob_fanion', 'tete', 'applis', 'Le bob à fanion', 'Se gagne avec un haut fait : Valide une case au niveau « Costaud ».', 'haut_fait', null, 26),
  ('tete:casque_carapace', 'tete', 'applis', 'Le casque-carapace', 'Se gagne avec un haut fait : Écris une tortue qui pond sur la plage pendant un match.', 'haut_fait', null, 27),
  ('visage:lunettes_rayons', 'visage', 'clin', 'Les lunettes à rayons… de soleil', '', 'credits', 40, 1),
  ('visage:loup', 'visage', 'heros', 'Loup de justicier·e', '', 'credits', 40, 2),
  ('visage:monocle_pixels', 'visage', 'heros', 'Le monocle à pixels', '', 'credits', 40, 3),
  ('visage:cache_oeil', 'visage', 'pirate', 'Cache-œil', '', 'credits', 40, 4),
  ('visage:ski_yeux', 'visage', 'lycee', 'Lunettes de ski sur les yeux', '', 'credits', 40, 5),
  ('visage:epingles', 'visage', 'punk', 'Épingles à nourrice', '', 'credits', 40, 6),
  ('visage:implant', 'visage', 'cyber', 'Implant neural', '', 'credits', 40, 7),
  ('visage:visiere', 'visage', 'cyber', 'Visière holo', '', 'credits', 40, 8),
  ('visage:lunettes_ecran', 'visage', 'cyber', 'Lunettes-écran', '', 'credits', 40, 9),
  ('visage:fleur_oreille', 'visage', 'nature', 'Fleur de frangipanier à l’oreille', '', 'credits', 40, 10),
  ('visage:lunettes', 'visage', 'classique', 'Lunettes de vue', '', 'credits', 40, 11),
  ('visage:pansement', 'visage', 'classique', 'Pansement', '', 'credits', 40, 12),
  ('visage:peinture', 'visage', 'classique', 'Peinture néon', '', 'credits', 40, 13),
  ('visage:monocle_hublot', 'visage', 'applis', 'Le monocle-hublot', 'Se gagne avec un haut fait : Fais avancer la Luciole avec ton premier programme juste.', 'haut_fait', null, 14),
  ('cou:coeur_capsule', 'cou', 'clin', 'Le cœur en capsule', '', 'credits', 40, 1),
  ('cou:ceinture_tout_ranger', 'cou', 'clin', 'La ceinture à tout ranger', '', 'credits', 40, 2),
  ('cou:baladeur_galaxie', 'cou', 'clin', 'Le baladeur intergalactique', '', 'credits', 40, 3),
  ('cou:calculette_9000', 'cou', 'clin', 'La calculette de puissance (plus de 9 000)', '', 'credits', 40, 4),
  ('cou:grenouille_porte_monnaie', 'cou', 'clin', 'La grenouille porte-monnaie', '', 'credits', 40, 5),
  ('cou:boussole_gouter', 'cou', 'clin', 'La boussole qui montre le goûter', '', 'credits', 40, 6),
  ('cou:perle_noire', 'cou', 'clin', 'La perle noire du lagon', '', 'credits', 40, 7),
  ('cou:multiprise', 'cou', 'classe', 'La multiprise en sautoir', '', 'haut_fait', null, 8),
  ('cou:cle_usb', 'cou', 'classe', 'La clé USB retrouvée', '', 'haut_fait', null, 9),
  ('cou:ceinture_boucle', 'cou', 'heros', 'Ceinture à grosse boucle', '', 'credits', 40, 10),
  ('cou:boussole', 'cou', 'pirate', 'Boussole en pendentif', '', 'credits', 40, 11),
  ('cou:badges', 'cou', 'punk', 'Badges', '', 'credits', 40, 12),
  ('cou:cable_prise', 'cou', 'cyber', 'Câble à prise', '', 'credits', 40, 13),
  ('cou:collier_coquillages', 'cou', 'nature', 'Collier de coquillages', '', 'credits', 40, 14),
  ('cou:noeud_chrono', 'cou', 'applis', 'Le nœud pap’ à chrono', 'Se gagne avec un haut fait : Construis un plan qui tient en dix minutes (30 à 50 points).', 'haut_fait', null, 15),
  ('cou:collier_sonar', 'cou', 'applis', 'Le collier-sonar', 'Se gagne avec un haut fait : Atteins les grottes, à 250 m : tu as fini l’expédition.', 'haut_fait', null, 16),
  ('dos:cape_serviette', 'dos', 'clin', 'La cape-serviette de plage', '', 'credits', 100, 1),
  ('dos:doukabe_dos', 'dos', 'clin', 'Le doukabé à dos', '', 'credits', 100, 2),
  ('dos:chaise_accoudoirs', 'dos', 'classe', 'La chaise à accoudoirs (trône de la salle)', '', 'haut_fait', null, 3),
  ('dos:cape', 'dos', 'heros', 'Cape au vent', '', 'credits', 100, 4),
  ('dos:drapeau', 'dos', 'pirate', 'Drapeau noir au margouillat', '', 'credits', 100, 5),
  ('dos:guitare', 'dos', 'punk', 'Guitare bricolée', '', 'credits', 100, 6),
  ('dos:turbine_dos', 'dos', 'cyber', 'Turbine dorsale', '', 'credits', 100, 7),
  ('dos:sac_recup', 'dos', 'cyber', 'Sac à dos de récupération', '', 'credits', 100, 8),
  ('dos:sac_antenne', 'dos', 'cyber', 'Sac-antenne', '', 'credits', 100, 9),
  ('dos:jetpack', 'dos', 'cyber', 'Réacteurs à vapeur', '', 'credits', 100, 10),
  ('dos:ailes_fee', 'dos', 'nature', 'Ailes de fée', '', 'credits', 100, 11),
  ('dos:ailes_libellule', 'dos', 'nature', 'Ailes de libellule', '', 'credits', 100, 12),
  ('dos:ailes_roussette', 'dos', 'nature', 'Ailes de roussette', '', 'credits', 100, 13),
  ('dos:ailes_circuit', 'dos', 'fidelite', 'Ailes de circuit imprimé', '', 'haut_fait', null, 14),
  ('main:manique_infini', 'main', 'clin', 'La manique de l’infini', '', 'credits', 40, 1),
  ('main:louche_tonnerre', 'main', 'clin', 'La louche du tonnerre', '', 'credits', 40, 2),
  ('main:couvercle_liberte', 'main', 'clin', 'Le couvercle de la liberté', '', 'credits', 40, 3),
  ('main:pelote_voisinage', 'main', 'clin', 'La pelote du gentil voisinage', '', 'credits', 40, 4),
  ('main:corde_franchise', 'main', 'clin', 'La corde à sauter de la franchise', '', 'credits', 40, 5),
  ('main:mangue_etoiles', 'main', 'clin', 'La mangue de cristal à quatre étoiles', '', 'credits', 40, 6),
  ('main:style_trois_baguettes', 'main', 'clin', 'Le style à trois baguettes', '', 'credits', 40, 7),
  ('main:bateau_mouton', 'main', 'clin', 'Le bateau-mouton', '', 'credits', 40, 8),
  ('main:tresor_une_piece', 'main', 'clin', 'Le trésor en une seule pièce', '', 'credits', 40, 9),
  ('main:crochet_tricot', 'main', 'clin', 'Le crochet… à tricoter', '', 'credits', 40, 10),
  ('main:maki_sushi', 'main', 'clin', 'Le maki… sushi', '', 'credits', 40, 11),
  ('main:ventilateur', 'main', 'classe', 'Le ventilateur qui marche encore', '', 'haut_fait', null, 12),
  ('main:feutre', 'main', 'classe', 'Le feutre qui écrit encore', '', 'haut_fait', null, 13),
  ('main:telecommande', 'main', 'classe', 'La télécommande du projecteur', '', 'haut_fait', null, 14),
  ('main:dessin_karim', 'main', 'classe', 'Le dessin de Karim', '', 'haut_fait', null, 15),
  ('main:bouteille_percee', 'main', 'classe', 'La bouteille d’eau percée', '', 'haut_fait', null, 16),
  ('main:gants_geants', 'main', 'heros', 'Gants géants', '', 'credits', 40, 17),
  ('main:longue_vue', 'main', 'pirate', 'Longue-vue', '', 'credits', 40, 18),
  ('main:carte_tresor', 'main', 'pirate', 'Carte au trésor', '', 'credits', 40, 19),
  ('main:bouteille_message', 'main', 'pirate', 'Bouteille à la mer', '', 'credits', 40, 20),
  ('main:megaphone', 'main', 'punk', 'Mégaphone', '', 'credits', 40, 21),
  ('main:bombe', 'main', 'punk', 'Bombe de peinture', '', 'credits', 40, 22),
  ('main:enceinte', 'main', 'punk', 'Enceinte bricolée', '', 'credits', 40, 23),
  ('main:bras_meca', 'main', 'cyber', 'Bras mécanique à pince', '', 'credits', 40, 24),
  ('main:cle', 'main', 'cyber', 'Clé à molette', '', 'credits', 40, 25),
  ('main:baton_lumineux', 'main', 'cyber', 'Bâton lumineux', '', 'credits', 40, 26),
  ('main:baton_bourgeon', 'main', 'nature', 'Bâton qui bourgeonne', '', 'credits', 40, 27),
  ('main:lanterne', 'main', 'nature', 'Lanterne', '', 'credits', 40, 28),
  ('main:parapluie', 'main', 'classique', 'Parapluie de la saison des pluies', '', 'credits', 40, 29),
  ('main:de_flottille', 'main', 'applis', 'Le dé de la Flottille', 'Se gagne avec un haut fait : Suis ton premier cours-quiz jusqu’au bout, en classe.', 'haut_fait', null, 30),
  ('main:micro_paillettes', 'main', 'applis', 'Le micro à paillettes', 'Se gagne avec un haut fait : Évalue-toi après ton premier oral blanc.', 'haut_fait', null, 31),
  ('main:case_surprise', 'main', 'applis', 'La case-surprise', 'Se gagne avec un haut fait : Ouvre et valide ta première case du calendrier.', 'haut_fait', null, 32),
  ('epaule:kraken_peluche', 'epaule', 'clin', 'Le kraken en peluche', '', 'credits', 40, 1),
  ('epaule:pinces_linge', 'epaule', 'clin', 'Les pinces à linge rebelles', '', 'credits', 40, 2),
  ('epaule:souris_marche', 'epaule', 'classe', 'La souris qui marche', '', 'haut_fait', null, 3),
  ('epaule:perroquet_robot', 'epaule', 'pirate', 'Perroquet-robot', '', 'credits', 40, 4),
  ('epaule:coelacanthe', 'epaule', 'lycee', 'Cœlacanthe en peluche', '', 'credits', 40, 5),
  ('epaule:veste_ecussons', 'epaule', 'punk', 'Veste à écussons', '', 'credits', 40, 6),
  ('epaule:drone', 'epaule', 'cyber', 'Drone de poche', '', 'credits', 40, 7),
  ('epaule:souimanga', 'epaule', 'nature', 'Souimanga sur l’épaule', '', 'credits', 40, 8),
  ('epaule:echarpe', 'epaule', 'classique', 'Écharpe', '', 'credits', 40, 9),
  ('epaule:kishali', 'epaule', 'classique', 'Kishali sur les épaules', '', 'libre', null, 10),
  ('epaule:bulle_luci', 'epaule', 'applis', 'La bulle de LUCI', 'Se gagne avec un haut fait : Corrige un programme après une erreur, jusqu’à ce qu’il marche.', 'haut_fait', null, 11),
  ('epaule:bebe_tortue', 'epaule', 'applis', 'Le bébé tortue', 'Se gagne avec un haut fait : Corrige ta tortue après un match, puis relance-la.', 'haut_fait', null, 12),
  ('pieds:eclairs_chocolat', 'pieds', 'clin', 'Les éclairs au chocolat', '', 'credits', 40, 1),
  ('pieds:nuage_taxi', 'pieds', 'clin', 'Le nuage-taxi', '', 'credits', 40, 2),
  ('pieds:barges_pieds', 'pieds', 'clin', 'Les barges aux pieds', '', 'credits', 40, 3),
  ('pieds:bottes_conserve', 'pieds', 'clin', 'Les bottes en conserve', '', 'credits', 40, 4),
  ('pieds:bottes_heros', 'pieds', 'heros', 'Bottes à revers', '', 'credits', 40, 5),
  ('pieds:bottes_pirate', 'pieds', 'pirate', 'Bottes à boucle', '', 'credits', 40, 6),
  ('pieds:rangers', 'pieds', 'punk', 'Grosses chaussures', '', 'credits', 40, 7),
  ('pieds:skate', 'pieds', 'punk', 'Skate', '', 'credits', 40, 8),
  ('pieds:ressorts', 'pieds', 'cyber', 'Ressorts sous les pieds', '', 'credits', 40, 9),
  ('pieds:ballon_foot', 'pieds', 'classique', 'Ballon de foot', '', 'credits', 40, 10),
  ('pieds:palmes_lagon', 'pieds', 'applis', 'Les palmes du lagon', 'Se gagne avec un haut fait : Finis le parcours des quatre missions.', 'haut_fait', null, 11),
  ('autour:aura_energie', 'autour', 'heros', 'Aura d’énergie', '', 'credits', 100, 1),
  ('autour:eclairs', 'autour', 'heros', 'Éclairs', '', 'credits', 100, 2),
  ('autour:onomatopee', 'autour', 'heros', 'Étoile « ! » de BD', '', 'credits', 100, 3),
  ('autour:pieces_or', 'autour', 'pirate', 'Pièces d’or qui tournent', '', 'credits', 100, 4),
  ('autour:notes', 'autour', 'punk', 'Notes de musique', '', 'credits', 100, 5),
  ('autour:aura', 'autour', 'cyber', 'Aura néon', '', 'credits', 100, 6),
  ('autour:pixels', 'autour', 'cyber', 'Pluie de pixels', '', 'credits', 100, 7),
  ('autour:lucioles', 'autour', 'nature', 'Lucioles', '', 'credits', 100, 8),
  ('autour:papillons', 'autour', 'nature', 'Papillons', '', 'credits', 100, 9),
  ('autour:bulles', 'autour', 'nature', 'Bulles du lagon', '', 'credits', 100, 10),
  ('autour:flamme_apprivoisee', 'autour', 'applis', 'La flamme apprivoisée', 'Se gagne avec un haut fait : Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.', 'haut_fait', null, 11),
  ('autour:projecteur_poursuite', 'autour', 'applis', 'Le projecteur de poursuite', 'Se gagne avec un haut fait : Fais valider ta question par ton enseignant·e.', 'haut_fait', null, 12),
  ('autour:guirlande_cases', 'autour', 'applis', 'La guirlande de cases', 'Se gagne avec un haut fait : Valide des cases de trois thèmes différents.', 'haut_fait', null, 13),
  ('autour:aura_etincelle', 'autour', 'fidelite', 'Aura étincelle', '', 'haut_fait', null, 14),
  ('autour:aura_halo', 'autour', 'fidelite', 'Aura halo', '', 'haut_fait', null, 15),
  ('autour:aura_supernova', 'autour', 'fidelite', 'Aura supernova', '', 'haut_fait', null, 16),
  ('compagnon:maki', 'compagnon', null, 'Maki', '', 'haut_fait', null, 0),
  ('compagnon:robot', 'compagnon', null, 'Petit robot', '', 'haut_fait', null, 0),
  ('compagnon:tortue', 'compagnon', null, 'Tortue serveur', '', 'haut_fait', null, 0),
  ('compagnon:roussette', 'compagnon', null, 'Roussette', '', 'haut_fait', null, 0);

-- -----------------------------------------------------------------------------
-- 3. Les hauts faits. Noms et phrases au tutoiement ; aucun rang, aucune série
--    de jours, aucune comparaison. Genre d'accord : qui l'accorde (serveur :
--    une fonction de la base, jamais la page ; seance : la page projetée de
--    l'enseignant·e, migration 0011 ; page : la page d'une feuille de TD ;
--    enseignant : l'enseignant·e).
-- -----------------------------------------------------------------------------
insert into commun.hauts_faits (application, id, nom, description, categorie, secret, indice, accord, xp, ordre, actif) values
  ('commun', 'coup-de-main', 'Coup de main', 'Aide un·e camarade à comprendre, sans faire à sa place.', 'entraide', false, null, 'enseignant', 20, 1, true),
  ('commun', 'explication-claire', 'Explication claire', 'Explique une notion à toute la classe.', 'entraide', false, null, 'enseignant', 20, 2, true),
  ('td', 'premiere-feuille', 'Première feuille', 'Valide en ligne ta première feuille de TD.', 'premiers_pas', false, null, 'page', 20, 1, true),
  ('td', 'erreur-surmontee', 'Erreur surmontée', 'Valide un exercice après au moins un essai raté.', 'perseverance', false, null, 'page', 20, 2, true),
  ('td', 'message-decode', 'Message décodé', 'Ouvre l’explication en français d’un message d’erreur de Python, puis corrige ton programme.', 'maitrise', true, 'Il paraît que certains messages d’erreur cachent un indice.', 'page', 20, 3, true),
  ('quizz_nsi', 'jusqu-au-bout', 'Jusqu’au bout', 'Suis ton premier cours-quiz jusqu’au bout, en classe.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('quizz_nsi', 'tour-du-plateau', 'Tour du plateau', 'Suis en classe des cours-quiz de trois thèmes différents du programme.', 'exploration', false, null, 'serveur', 20, 2, true),
  ('quizz_nsi', 'rebond', 'Rebond', 'Trouve la bonne réponse juste après une erreur, pendant un cours-quiz en classe.', 'perseverance', false, null, 'seance', 20, 3, true),
  ('grand_oral', 'premier-passage', 'Premier passage', 'Évalue-toi après ton premier oral blanc.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('grand_oral', 'ni-trop-ni-trop-peu', 'Ni trop ni trop peu', 'Construis un plan qui tient en dix minutes (30 à 50 points).', 'maitrise', false, null, 'serveur', 20, 2, true),
  ('grand_oral', 'vous-avez-un-sujet', 'Tu as un sujet !', 'Fais valider ta question par ton enseignant·e.', 'creation', false, null, 'serveur', 20, 3, true),
  ('vacances', 'premiere-case', 'Première case', 'Ouvre et valide ta première case du calendrier.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('vacances', 'cinq-jours', 'Cinq jours, à ton rythme', 'Valide des cases cinq jours différents, dans l’ordre que tu veux.', 'perseverance', false, null, 'serveur', 20, 2, true),
  ('vacances', 'dix-cases', 'Dix cases', 'Valide dix cases du calendrier, à ton rythme.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('vacances', 'calendrier-complet', 'Calendrier complet', 'Valide toutes les cases d’un calendrier, rattrapages compris.', 'perseverance', false, null, 'serveur', 30, 4, true),
  ('vacances', 'costaud', 'Costaud', 'Valide une case au niveau « Costaud ».', 'maitrise', false, null, 'serveur', 20, 5, true),
  ('vacances', 'cinq-fois-costaud', 'Cinq fois costaud', 'Valide cinq cases au niveau « Costaud ».', 'maitrise', false, null, 'serveur', 20, 6, true),
  ('vacances', 'jamais-trop-tard', 'Jamais trop tard', 'Rattrape trois cases après l’ouverture de leur corrigé.', 'perseverance', false, null, 'serveur', 20, 7, true),
  ('vacances', 'tous-les-themes', 'Trois thèmes explorés', 'Valide des cases de trois thèmes différents.', 'exploration', false, null, 'serveur', 20, 8, true),
  ('vacances', 'toutes-les-sortes', 'Toutes les sortes de mini-jeux', 'Joue à chacune des sortes de mini-jeux du calendrier.', 'exploration', false, null, 'serveur', 20, 9, false),
  ('gombessa', 'premiere-plongee', 'Première plongée', 'Fais avancer la Luciole avec ton premier programme juste.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('gombessa', 'les-grottes-du-gombessa', 'Les grottes du gombessa', 'Atteins les grottes, à 250 m : tu as fini l’expédition.', 'exploration', false, null, 'serveur', 30, 2, true),
  ('gombessa', 'debogage', 'Débogage', 'Corrige un programme après une erreur, jusqu’à ce qu’il marche.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('lagon', 'premiere-manche', 'Première manche', 'Joue une manche jusqu’au bout.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('lagon', 'ponte-reussie', 'Ponte réussie', 'Écris une tortue qui pond sur la plage pendant un match.', 'creation', false, null, 'serveur', 20, 2, true),
  ('lagon', 'rematch', 'Rematch', 'Corrige ta tortue après un match, puis relance-la.', 'perseverance', false, null, 'serveur', 20, 3, true),
  ('lagon', 'le-parcours', 'Le parcours', 'Finis le parcours des quatre missions.', 'exploration', false, null, 'serveur', 30, 4, true),
  ('court_circuit', 'premier-circuit', 'Premier circuit', 'Fais avancer ton robot jusqu’au bout d’un circuit.', 'premiers_pas', false, null, 'serveur', 20, 1, true),
  ('court_circuit', 'sortie-de-la-grotte', 'Sortie de la grotte', 'Trouve la sortie de la grotte avec une boucle.', 'exploration', false, null, 'serveur', 20, 2, true),
  ('alien', 'sur-la-piste', 'Sur la piste', 'Réussis cinq programmes en suivant l’alien.', 'exploration', false, null, 'serveur', 20, 1, true),
  ('commun', 'premiere-planque', 'Première planque', 'Entre dans ta planque avec ton code.', 'premiers_pas', false, null, 'serveur', 10, 0, false),
  ('td', 'lecteur-de-traces', 'Lecture de traces', 'Lis jusqu’au bout le message d’erreur de Python.', 'maitrise', false, null, 'page', 20, 9, false),
  ('grand_oral', 'ma-question', 'Ma question', 'Écris la question de ton Grand oral.', 'creation', false, null, 'serveur', 20, 9, false);
-- Les trois derniers viennent de la démonstration du site (assets/compte-commun.js) :
-- inscrits inactifs (rien ne les accorde : premiere-planque, ou doublon de
-- message-decode et vous-avez-un-sujet), pour qu'aucun identifiant de la
-- démonstration ne soit repris plus tard avec un autre sens.

insert into commun.recompenses (application, haut_fait, element_id) values
  ('commun', 'coup-de-main', 'cou:cle_usb'),
  ('commun', 'explication-claire', 'main:telecommande'),
  ('td', 'erreur-surmontee', 'compagnon:robot'),
  ('quizz_nsi', 'jusqu-au-bout', 'main:de_flottille'),
  ('quizz_nsi', 'tour-du-plateau', 'tete:chapeau_pion'),
  ('quizz_nsi', 'rebond', 'autour:flamme_apprivoisee'),
  ('grand_oral', 'premier-passage', 'main:micro_paillettes'),
  ('grand_oral', 'ni-trop-ni-trop-peu', 'cou:noeud_chrono'),
  ('grand_oral', 'vous-avez-un-sujet', 'autour:projecteur_poursuite'),
  ('vacances', 'premiere-case', 'main:case_surprise'),
  ('vacances', 'costaud', 'tete:bob_fanion'),
  ('vacances', 'tous-les-themes', 'autour:guirlande_cases'),
  ('gombessa', 'premiere-plongee', 'visage:monocle_hublot'),
  ('gombessa', 'premiere-plongee', 'compagnon:tortue'),
  ('gombessa', 'les-grottes-du-gombessa', 'cou:collier_sonar'),
  ('gombessa', 'debogage', 'epaule:bulle_luci'),
  ('lagon', 'premiere-manche', 'compagnon:maki'),
  ('lagon', 'ponte-reussie', 'tete:casque_carapace'),
  ('lagon', 'rematch', 'epaule:bebe_tortue'),
  ('lagon', 'le-parcours', 'pieds:palmes_lagon'),
  ('court_circuit', 'sortie-de-la-grotte', 'compagnon:roussette');

-- -----------------------------------------------------------------------------
-- 4. Les activités reconnues (générées depuis la bibliothèque)
-- -----------------------------------------------------------------------------
insert into commun.activites (application, evenement, cle, nom, theme) values
  ('td', 'feuille_validee', 'td:nsi1-activites-logique', 'Activités logiques : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for-2', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-for-3', 'Boucle fermée : for : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while-2', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-boucle-while-3', 'Boucle ouverte : while : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-casse-du-siecle', 'Le Casse du Siècle : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-commandes-linux', 'Commandes Linux : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions-2', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-conditions-3', 'Les conditions : if : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-defi-conversions', 'Défi de conversions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-boucles-imbriquees', 'Boucles imbriquées : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-cryptographie', 'La science du secret : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-cryptographie-2', 'La science du secret : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-noel', 'DM de Noël : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-premiers-pas', 'Premiers pas en Python : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-dm-while-pyramide', 'Boucle while : pyramide : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-boucles', 'Exercices : les boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions-2', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conditions-3', 'Exercices : les conditions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-conversions', 'Conversions de bases : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes-2', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-csv-listes-de-listes-3', 'CSV et listes de listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions-2', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-fonctions-3', 'Les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-listes', 'Les listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-listes-fonctions', 'Fonctions sur les listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-parcours-listes', 'Parcourir des listes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-exercices-variables', 'Les variables : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-golden-sac', 'Opération Golden Sac : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-golden-sac-2', 'Golden Sac (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-liste-ou-dictionnaire', 'Liste ou dictionnaire ? : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-2', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-3', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-4', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-mission-fonctions-5', 'Interception des pirates : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-odyssee-du-livreur', 'L’Odyssée du Livreur : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-odyssee-du-livreur-2', 'L’Odyssée (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-operation-ghost', 'Opération GHOST : TP Linux en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles-2', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-recapitulatif-boucles-3', 'Conditions et boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-atelier', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-mini', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-seance-revision-route', 'Séance de révision : Séance en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-boucles', 'TP : les boucles : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-pygame-attrape-objets', 'Attrape les objets : TP en ligne', null),
  ('td', 'feuille_validee', 'td:nsi1-tp-pygame-attrape-objets-2', 'Attrape les objets (feuille 2) : TP en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-cartes-avance', 'Un jeu de cartes : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-fraction', 'La classe Fraction : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-itineraire', 'La classe Chemin : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-liste', 'La classe Recette : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-dm-poo-pile', 'La classe Pile : TD en ligne', null),
  ('td', 'feuille_validee', 'td:nsit-poo-bataille', 'La classe CarteBataille : TD en ligne', null),
  ('td', 'feuille_validee', 'td:snt-activite-conversion-binaire', 'Décimal et binaire : TD en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python', 'Alien-Python (feuille 1) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python-2', 'Alien-Python (feuille 2) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-alien-python-3', 'Alien-Python (feuille 3) : activité en ligne', null),
  ('td', 'feuille_validee', 'td:snt-mission-reboucheur', 'Mission Reboucheur : carnet de bord en ligne', null),
  ('td', 'feuille_validee', 'td:tle-commandes-linux', 'Commandes et système Linux : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-commandes-linux-2', 'Commandes et système Linux, exercices : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-conversion-binaire-liste', 'Binaire et listes : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-pile', 'Piles et files : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-recherche-dict', 'Recherche linéaire : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-recursivite', 'La récursivité en famille : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-structures-imbriquees', 'Structures imbriquées : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-tri-fusion', 'Le tri fusion : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-tri-insertion', 'Le tri par insertion : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-dm-trouver-max', 'Trouver le maximum : DM en ligne', null),
  ('td', 'feuille_validee', 'td:tle-ordonnancement-td', 'Ordonnancement : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-poo-td1', 'La POO : penser en objets : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-poo-td2', 'La POO : penser en objets : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions', 'Rappel, les fonctions : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions-2', 'Rappel, les fonctions (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-fonctions-3', 'Rappel, les fonctions (feuille 3) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-morpion', 'Rappel de 1re NSI, le morpion : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-rappels-morpion-2', 'Rappel de 1re NSI, le morpion (feuille 2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-abr', 'Arbres de recherche : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-dictionnaires-1', 'Dictionnaires · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-dictionnaires-2', 'Dictionnaires · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-graphes-1', 'Graphes · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-graphes-2', 'Graphes · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-piles-files-1', 'Piles et files · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-piles-files-2', 'Piles et files · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-1', 'Processus · TD type bac (1/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-2', 'Processus · TD type bac (2/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-processus-3', 'Processus · TD type bac (3/3)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-routage-1', 'Routage · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-routage-2', 'Routage · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-1-1', 'SQL : interroger · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-1-2', 'SQL : interroger · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-2-1', 'SQL : joindre, modifier · TD type bac (1/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-bac-sql-2-2', 'SQL : joindre, modifier · TD type bac (2/2)', null),
  ('td', 'feuille_validee', 'td:tle-td-conversions-ospf', 'Débits et coût OSPF : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-os-processus', 'OS, fichiers et processus : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-parcours-arbres', 'Parcours d’arbres : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-parcours-arbres-2', 'Parcours d’arbres (2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-recherche-dichotomique', 'Mission haute fréquence : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-td-recherche-dichotomique-2', 'Haute fréquence (2) : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tp-poo-cartes', 'TP de POO, les cartes : TP en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tp-representations-graphe', 'Représenter un graphe : TP en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tri-bal-des-tris', 'Le bal des tris : TD en ligne', null),
  ('td', 'feuille_validee', 'td:tle-tri-bal-des-tris-2', 'Le bal des tris : TD en ligne', null),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:abr', 'Cours-quiz : Arbres binaires de recherche', 'nsi-tle-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:arbres-binaires', 'Cours-quiz : Arbres binaires', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:binaire', 'Cours-quiz : Binaire et hexadécimal', 'nsi-1re-2019.types-de-base'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:chaines', 'Cours-quiz : Chaînes de caractères', 'nsi-1re-2019.types-de-base'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:conditions-boucles', 'Cours-quiz : Conditions et boucles', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:dichotomie', 'Cours-quiz : Recherche dichotomique', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:dictionnaires', 'Cours-quiz : Dictionnaires', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:fonctions', 'Cours-quiz : Fonctions', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:gloutons', 'Cours-quiz : Algorithmes gloutons', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:graphes', 'Cours-quiz : Graphes', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:listes', 'Cours-quiz : Tableaux (listes)', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:parcours-tableau', 'Cours-quiz : Parcours d’un tableau', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:piles-files', 'Cours-quiz : Piles et files', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:poo', 'Cours-quiz : Programmation objet', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:processus', 'Cours-quiz : Processus et ordonnancement', 'nsi-tle-2019.architecture-os-reseaux'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:recursivite', 'Cours-quiz : Récursivité', 'nsi-tle-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-conditions-boucles', 'Cours-quiz : Séance de révision : conditions, boucles, fonctions', 'nsi-1re-2019.langages'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-piles-files', 'Cours-quiz : Piles et files', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:revision-poo-piles-files', 'Cours-quiz : POO, piles, files et rappels', 'nsi-tle-2019.structures-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:routage', 'Cours-quiz : Routage : RIP et OSPF', 'nsi-tle-2019.architecture-os-reseaux'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:sql', 'Cours-quiz : Bases de données et SQL', 'nsi-tle-2019.bases-de-donnees'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tri-fusion', 'Cours-quiz : Tri fusion', 'nsi-tle-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tris', 'Cours-quiz : Tris par sélection et insertion', 'nsi-1re-2019.algorithmique'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:tuples', 'Cours-quiz : P-uplets (tuples)', 'nsi-1re-2019.types-construits'),
  ('quizz_nsi', 'cours_quiz_suivi', 'quiz:variables', 'Cours-quiz : Variables et opérateurs', 'nsi-1re-2019.langages')
on conflict (application, cle) do nothing;

-- -----------------------------------------------------------------------------
-- 5. Les trophées offerts : la fiche et la page de la classe montrent le motif
--    (même signature : create or replace)
-- -----------------------------------------------------------------------------
-- La fiche (0007), et pour chaque trophée offert son motif.
create or replace function commun.fiche(p_compte uuid)
returns jsonb language plpgsql stable set search_path = '' as $$
declare c commun.comptes; codes jsonb := '[]'::jsonb; l record; v_code text;
begin
  select * into c from commun.comptes x where x.id = p_compte;
  if c.id is null then return null; end if;
  select coalesce(jsonb_agg(jsonb_build_object('application', x.application, 'code_affiche', x.code_affiche, 'principal', x.principal)
                            order by x.principal desc, x.cree_le), '[]'::jsonb)
    into codes from commun.codes x where x.compte_id = p_compte;
  for l in select li.application, li.eleve_app_id, a.fn_par_id
             from commun.liens li join commun.applications a on a.id = li.application
            where li.compte_id = p_compte and a.fn_par_id is not null order by li.depuis loop
    v_code := null;
    begin
      execute format('select t.code_affiche from %s($1) t limit 1', l.fn_par_id::oid::regproc) into v_code using l.eleve_app_id;
    exception when others then
      raise warning 'commun.fiche : le connecteur de % a échoué (%)', l.application, sqlerrm;
    end;
    if v_code is not null then
      codes := codes || jsonb_build_array(jsonb_build_object('application', l.application, 'code_affiche', v_code, 'principal', false));
    end if;
  end loop;
  return jsonb_build_object(
    'pseudo', c.pseudo,
    'pseudo_provisoire', c.pseudo_provisoire,
    'avatar', c.avatar,
    'credits', c.credits,
    'codes', codes,
    'applications', coalesce((select jsonb_agg(distinct li.application) from commun.liens li where li.compte_id = p_compte), '[]'::jsonb),
    'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'nom', h.nom,
                                                                 'description', h.description, 'gagne_le', g.gagne_le)
                                              order by g.gagne_le)
                               from commun.hauts_faits_gagnes g
                               join commun.hauts_faits h on h.application = g.application and h.id = g.haut_fait
                              where g.compte_id = p_compte), '[]'::jsonb),
    'elements', coalesce((select jsonb_agg(d.element_id order by d.depuis) from commun.elements_debloques d where d.compte_id = p_compte), '[]'::jsonb),
    'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'origine', d.origine, 'motif', d.motif, 'depuis', d.depuis) order by d.depuis)
                            from commun.elements_debloques d where d.compte_id = p_compte and d.origine <> 'achat'), '[]'::jsonb),
    'journal', coalesce((select jsonb_agg(jsonb_build_object('le', j.cree_le, 'application', j.application, 'evenement', j.evenement,
                                                            'nom', coalesce(t.nom, b.nom), 'credits', j.xp, 'motif', j.motif) order by j.cree_le desc)
                           from (select * from commun.xp_journal x where x.compte_id = p_compte order by x.cree_le desc limit 100) j
                           left join commun.baremes b on b.application = j.application and b.evenement = j.evenement
                           left join commun.activites t on t.application = j.application and t.cle = j.cle), '[]'::jsonb),
    'cree_le', c.cree_le);
end $$;

-- La fusion (0007), qui garde aussi le motif d'un trophée offert et les classes
-- communes du compte absorbé (0007 les perdait : la ligne partait avec le compte).
create or replace function commun.fusionner(p_garder uuid, p_absorber uuid)
returns void language plpgsql volatile set search_path = '' as $$
declare a record;
begin
  if p_garder is null or p_absorber is null or p_garder = p_absorber then return; end if;
  for a in select x.fn_fusion from commun.applications x where x.mode = 'native' and x.fn_fusion is not null loop
    execute format('select %s($1, $2)', a.fn_fusion::oid::regproc) using p_garder, p_absorber;
  end loop;
  update commun.liens set compte_id = p_garder where compte_id = p_absorber;
  update commun.codes set compte_id = p_garder, principal = false where compte_id = p_absorber;
  insert into commun.hauts_faits_gagnes (compte_id, application, haut_fait, gagne_le, par)
  select p_garder, g.application, g.haut_fait, g.gagne_le, g.par from commun.hauts_faits_gagnes g where g.compte_id = p_absorber
  on conflict (compte_id, application, haut_fait) do update set gagne_le = least(commun.hauts_faits_gagnes.gagne_le, excluded.gagne_le);
  insert into commun.elements_debloques (compte_id, element_id, origine, depuis, motif, enseignant_id)
  select p_garder, d.element_id, d.origine, d.depuis, d.motif, d.enseignant_id from commun.elements_debloques d where d.compte_id = p_absorber
  on conflict (compte_id, element_id) do update set depuis = least(commun.elements_debloques.depuis, excluded.depuis);
  update commun.xp_journal j set compte_id = p_garder
   where j.compte_id = p_absorber
     and (j.cle is null or not exists (select 1 from commun.xp_journal k where k.compte_id = p_garder
                                         and k.application = j.application and k.cle = j.cle));
  -- Les classes communes (0008) suivent aussi le compte gardé.
  insert into commun.inscriptions (classe_id, compte_id, depuis)
  select i.classe_id, p_garder, i.depuis from commun.inscriptions i where i.compte_id = p_absorber
  on conflict (classe_id, compte_id) do nothing;
  delete from commun.comptes where id = p_absorber;
  update commun.comptes c set
    xp = coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder and j.xp > 0), 0),
    credits = greatest(0, coalesce((select sum(j.xp) from commun.xp_journal j where j.compte_id = p_garder), 0)),
    vu_le = now()
  where c.id = p_garder;
end $$;

-- La page d'une classe (0008), avec les trophées de chaque élève et leur motif.
create or replace function public.commun_prof_classe(p_code text, p_classe uuid)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; c commun.classes;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into c from commun.classes x where x.id = p_classe and x.enseignant_id = v.prof;
  if c.id is null then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  return jsonb_build_object('ok', true,
    'classe', jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte, 'applications', to_jsonb(c.applications),
      'lien', 'https://babash.github.io/Babash-NSI-SNT/eleve/?classe=' || c.code,
      'tableaux', coalesce((select jsonb_agg(jsonb_build_object('application', a.id, 'nom', a.nom, 'reference', l.reference,
                                     'adresse', case when a.adresse_prof is not null then a.adresse_prof || '#classe=' || l.reference end)
                                     order by a.nom, l.reference)
                              from commun.classes_liens l join commun.applications a on a.id = l.application where l.classe_id = c.id), '[]'::jsonb)),
    'eleves', coalesce((select jsonb_agg(jsonb_build_object(
                 'compte', k.id, 'pseudo', k.pseudo, 'avatar', k.avatar, 'xp', k.xp, 'credits', k.credits, 'vu_le', k.vu_le,
                 'codes', coalesce((select jsonb_agg(x.code_affiche order by x.principal desc) from commun.codes x where x.compte_id = k.id), '[]'::jsonb),
                 'hauts_faits', coalesce((select jsonb_agg(jsonb_build_object('application', g.application, 'id', g.haut_fait, 'gagne_le', g.gagne_le)
                                                           order by g.gagne_le) from commun.hauts_faits_gagnes g where g.compte_id = k.id), '[]'::jsonb),
                 'trophees', coalesce((select jsonb_agg(jsonb_build_object('element', d.element_id, 'nom', e.nom, 'origine', d.origine, 'motif', d.motif,
                                                                           'par', (select x.nom from commun.enseignants x where x.id = d.enseignant_id), 'depuis', d.depuis)
                                                        order by d.depuis)
                                         from commun.elements_debloques d join commun.elements e on e.id = d.element_id
                                        where d.compte_id = k.id and d.origine <> 'achat'), '[]'::jsonb))
               order by lower(k.pseudo))
             from commun.inscriptions i join commun.comptes k on k.id = i.compte_id where i.classe_id = c.id), '[]'::jsonb));
end $$;

-- Le gain (0007), avec un verrou sur le compte pour que le plafond du jour tienne en parallèle.
create or replace function commun.crediter(p_compte uuid, p_app text, p_evenement text, p_cle text, p_xp integer,
                                p_par text, p_motif text default null, p_enseignant uuid default null)
returns integer language plpgsql volatile set search_path = '' as $$
declare v integer := p_xp; deja integer;
begin
  if p_compte is null or v is null or v <= 0 then return 0; end if;
  -- Un verrou sur le compte : deux gains en même temps attendent l'un l'autre,
  -- et le plafond du jour tient (0007 le laissait dépasser en parallèle).
  perform 1 from commun.comptes c where c.id = p_compte for update;
  if p_par in ('application', 'page', 'seance') then
    -- Le plafond du jour, par application (hors hauts faits et attributions).
    select coalesce(sum(j.xp), 0) into deja from commun.xp_journal j
     where j.compte_id = p_compte and j.application = p_app and j.par in ('application', 'page', 'seance')
       and j.cree_le >= date_trunc('day', now(), 'Indian/Mayotte');
    v := least(v, greatest(0, (select a.plafond_xp_jour from commun.applications a where a.id = p_app) - deja));
    if v <= 0 then return 0; end if;
  end if;
  insert into commun.xp_journal (compte_id, application, evenement, cle, xp, motif, enseignant_id, par)
  values (p_compte, p_app, p_evenement, p_cle, v, p_motif, p_enseignant, p_par)
  on conflict (compte_id, application, cle) where cle is not null do nothing;
  if not found then return 0; end if;
  update commun.comptes c set xp = c.xp + v, credits = c.credits + v, vu_le = now() where c.id = p_compte;
  return v;
end $$;

-- Ouvrir son espace (0008), avec l'état « archivée » de chaque classe.
create or replace function public.commun_prof_ouvrir(p_code text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; e commun.enseignants;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into e from commun.enseignants x where x.id = v.prof;
  return jsonb_build_object('ok', true, 'nom', e.nom, 'etablissement', e.etablissement,
    'classes', coalesce((select jsonb_agg(jsonb_build_object('id', c.id, 'nom', c.nom, 'code', c.code, 'ouverte', c.ouverte, 'archivee', c.archivee,
                                 'applications', to_jsonb(c.applications),
                                 'eleves', (select count(*) from commun.inscriptions i where i.classe_id = c.id)) order by c.nom)
                           from commun.classes c where c.enseignant_id = e.id), '[]'::jsonb),
    'applications', coalesce((select jsonb_agg(jsonb_build_object('id', a.id, 'nom', a.nom, 'adresse_prof', a.adresse_prof) order by a.nom)
                                from commun.applications a
                               where exists (select 1 from commun.enseignants_liens l where l.enseignant_id = e.id and l.application = a.id)), '[]'::jsonb),
    'alarme', commun.echecs_heure('commun') > 200);
end $$;

-- Archiver une classe (ou la rouvrir) : archivée, elle est fermée aux
-- inscriptions et rangée à part ; rien n'est effacé.
create function public.commun_prof_archiver_classe(p_code text, p_classe uuid, p_archivee boolean)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record;
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  if not commun.classe_du_prof(v.prof, p_classe) then return jsonb_build_object('ok', false, 'message', 'Cette classe n''est pas à toi.'); end if;
  update commun.classes c set archivee = coalesce(p_archivee, true),
         ouverte = case when coalesce(p_archivee, true) then false else c.ouverte end
   where c.id = p_classe;
  return jsonb_build_object('ok', true, 'archivee', coalesce(p_archivee, true));
end $$;
revoke all on function public.commun_prof_archiver_classe(text, uuid, boolean) from public, anon, authenticated;
grant execute on function public.commun_prof_archiver_classe(text, uuid, boolean) to anon;
comment on function public.commun_prof_archiver_classe(text, uuid, boolean) is 'Compte commun, entrée enseignant·e. Archive une classe commune (inscriptions fermées, rangée à part) ou la désarchive ; rien n''est effacé.';

-- Offrir un trophée de la classe (« Les gimmicks de la classe », jamais un
-- compagnon ni un objet d'application, qui se gagnent) à un·e élève de ses
-- classes, avec un motif court, que l'élève lit dans sa planque.
create function public.commun_prof_offrir(p_code text, p_compte uuid, p_element text, p_motif text)
returns jsonb language plpgsql volatile security definer set search_path = '' as $$
declare v record; e commun.elements; m text := commun.nettoyer_texte(p_motif, 3, 80);
begin
  select * into v from commun.verifier_enseignant(p_code);
  if v.prof is null then return jsonb_build_object('ok', false, 'message', v.message); end if;
  select * into e from commun.elements x where x.id = left(p_element, 62) and x.acces = 'haut_fait' and x.famille = 'classe' and x.actif;
  if e.id is null then
    return jsonb_build_object('ok', false, 'message', 'Seul un trophée de la classe s''offre ; les compagnons et les objets des applications se gagnent.');
  end if;
  -- Les caractères de remplissage invisibles et la marque bidirectionnelle arabe,
  -- que commun.nettoyer_texte laisse passer (relecture du Gardien 36), sont refusés.
  if m is null or m ~ ('[' || chr(1564) || chr(4447) || chr(4448) || chr(6158) || chr(10240) || chr(12644) || chr(65440) || ']') then
    return jsonb_build_object('ok', false, 'message', 'Donne un motif de 3 à 80 caractères, lisible.');
  end if;
  if not commun.eleve_visible(v.prof, p_compte) then
    return jsonb_build_object('ok', false, 'message', 'Cet·te élève n''est dans aucune de tes classes.');
  end if;
  insert into commun.elements_debloques (compte_id, element_id, origine, motif, enseignant_id)
  values (p_compte, e.id, 'enseignant', m, v.prof) on conflict do nothing;
  if not found then return jsonb_build_object('ok', false, 'message', 'Cet·te élève l''a déjà.'); end if;
  return jsonb_build_object('ok', true, 'element', e.id, 'nom', e.nom);
end $$;
revoke all on function public.commun_prof_offrir(text, uuid, text, text) from public, anon, authenticated;
grant execute on function public.commun_prof_offrir(text, uuid, text, text) to anon;
comment on function public.commun_prof_offrir(text, uuid, text, text) is 'Compte commun, entrée enseignant·e. Offre un trophée de la classe (famille classe) à un·e élève de ses classes, avec un motif de 3 à 80 caractères, vu par l''élève et ses enseignant·e·s.';

-- -----------------------------------------------------------------------------
-- 6. Contrôle final : au moindre écart, arrêt (rien n'est appliqué)
-- -----------------------------------------------------------------------------
do $$
declare n integer;
begin
  select count(*) into n from commun.elements;
  if n <> 147 then raise exception 'Le catalogue doit avoir 147 éléments (146 et le margouillat), il en a % : arrêt.', n; end if;
  if (select count(*) from commun.elements where acces = 'libre') <> 4
     or (select count(*) from commun.elements where famille = 'classe') <> 9
     or (select count(*) from commun.elements where famille = 'fidelite' and acces = 'haut_fait') <> 4 then
    raise exception 'Les pièces libres (4 avec le margouillat), les 9 trophées de la classe ou les 4 objets de saison manquent : arrêt.';
  end if;
  if exists (select 1 from commun.elements where id in ('tete:bouchon_mamoudzou', 'main:perche_extensible')) then
    raise exception 'Un objet retiré par l''enseignant est au catalogue : arrêt.';
  end if;
  if exists (select 1 from commun.elements where acces = 'credits'
             and prix <> case when emplacement in ('dos', 'autour') then 100 else 40 end) then
    raise exception 'Un prix n''est pas 40 (100 pour le dos et autour) : arrêt.';
  end if;
  if (select count(*) from commun.elements where famille = 'applis' and acces = 'haut_fait') <> 15
     or exists (select 1 from commun.elements e where e.famille = 'applis'
                and (select count(*) from commun.recompenses r where r.element_id = e.id) <> 1) then
    raise exception 'Les 15 objets des applications doivent être débloqués chacun par un haut fait : arrêt.';
  end if;
  if exists (select 1 from commun.elements e where e.acces = 'haut_fait' and coalesce(e.famille, '') not in ('classe', 'fidelite')
             and not exists (select 1 from commun.recompenses r where r.element_id = e.id)) then
    raise exception 'Un objet à gagner n''est la récompense d''aucun haut fait : arrêt.';
  end if;
  if exists (select 1 from commun.hauts_faits h where h.nom ~* '(classement|rang|meilleur|record|affil|de suite|série|top|plus que)'
             or h.description ~* '(classement|rang |meilleur|record|affil|de suite|série|top |plus que)') then
    raise exception 'Un haut fait parle de rang, de série ou de comparaison : arrêt.';
  end if;
  if (select count(*) from commun.activites where application = 'td') < 100
     or (select count(*) from commun.activites where application = 'quizz_nsi') < 20
     or exists (select 1 from commun.activites where application = 'quizz_nsi' and theme is null) then
    raise exception 'Les activités reconnues sont incomplètes : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'commun'::regnamespace
             and (has_function_privilege('anon', p.oid, 'execute') or has_function_privilege('authenticated', p.oid, 'execute'))) then
    raise exception 'Une fonction de commun est appelable par anon ou par authenticated : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_proc p where p.pronamespace = 'public'::regnamespace and p.proname like 'commun\_%'
             and (has_function_privilege('authenticated', p.oid, 'execute') or not has_function_privilege('anon', p.oid, 'execute')
                  or not p.prosecdef or p.proconfig is null)) then
    raise exception 'Une fonction commun_ n''a pas les bons droits : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_class c where c.relnamespace = 'commun'::regnamespace and c.relkind = 'r'
             and (not c.relrowsecurity or has_table_privilege('anon', c.oid, 'select, insert, update, delete'))) then
    raise exception 'Une table de commun est ouverte ou sans RLS : arrêt.';
  end if;
  if exists (select 1 from pg_catalog.pg_constraint c where c.contype = 'f' and c.connamespace = 'commun'::regnamespace
             and not exists (select 1 from pg_catalog.pg_index i where i.indrelid = c.conrelid
                             and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] @> c.conkey
                             and (i.indkey::int2[])[0:cardinality(c.conkey) - 1] <@ c.conkey)) then
    raise exception 'Une clé étrangère de commun n''a pas d''index : arrêt.';
  end if;
end $$;

commit;
