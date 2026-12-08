-- Base unique « Babash - applications », après remise-a-zero-des-comptes.sql : vérification en lecture seule
-- (count(*) et métadonnées ; aucune valeur n'est lue). Se colle dans l'éditeur SQL, ou se lance par l'outil execute_sql.
-- Les tables vidées doivent être à 0 (« ok »), juste après la remise à zéro : lagon.compteurs se remplit de nouveau
-- dès qu'une page de Lagon Arena s'ouvre (le ménage écrit sa date), ce qui n'est pas un écart. Les tables gardées et celles de Hello GO se comparent à la colonne
-- « Après » du bilan affiché par la remise à zéro (« à comparer ») : elles peuvent avoir bougé depuis, si une page a servi.
-- Les nombres du 8/12/2026 (avant la remise à zéro) sont rappelés pour mémoire.
with plan(ordre, schema_nom, table_nom, sort, le_8_12) as (values
  (101, 'commun', 'sessions', 'vidée', 0), (102, 'commun', 'codes', 'vidée', 0), (103, 'commun', 'liens', 'vidée', 0),
  (104, 'commun', 'inscriptions', 'vidée', 0), (105, 'commun', 'elements_debloques', 'vidée', 0),
  (106, 'commun', 'hauts_faits_gagnes', 'vidée', 0), (107, 'commun', 'xp_journal', 'vidée', 0),
  (108, 'commun', 'classes_liens', 'vidée', 0), (109, 'commun', 'enseignants_liens', 'vidée', 0),
  (110, 'commun', 'classes', 'vidée', 0), (111, 'commun', 'comptes', 'vidée', 0), (112, 'commun', 'enseignants', 'vidée', 0),
  (201, 'public', 'gb_evenements', 'vidée', 2840), (202, 'public', 'gb_eleves', 'vidée', 25),
  (203, 'public', 'gb_classes', 'vidée', 1), (204, 'public', 'gb_profs', 'vidée', 1),
  (301, 'public', 'alien_progress', 'vidée', 0), (302, 'public', 'alien_students', 'vidée', 0), (303, 'public', 'alien_classes', 'vidée', 0),
  (401, 'lagon', 'scores', 'vidée', 0), (402, 'lagon', 'programmes', 'vidée', 0), (403, 'lagon', 'joueurs_jetons', 'vidée', 0),
  (404, 'lagon', 'salles_secrets', 'vidée', 0), (405, 'lagon', 'joueurs', 'vidée', 0), (406, 'lagon', 'salles', 'vidée', 0),
  (407, 'lagon', 'pantheon', 'vidée', 0), (408, 'lagon', 'compteurs', 'vidée', 4),
  (501, 'court_circuit', 'programmes', 'vidée', 3), (502, 'court_circuit', 'eleves', 'vidée', 4),
  (601, 'vacances', 'resultats', 'vidée', 0), (602, 'vacances', 'sessions', 'vidée', 0), (603, 'vacances', 'inscriptions', 'vidée', 0),
  (604, 'vacances', 'cases', 'vidée', 0), (605, 'vacances', 'calendriers', 'vidée', 0), (606, 'vacances', 'eleves', 'vidée', 0),
  (607, 'vacances', 'enseignants', 'vidée', 0),
  (901, 'commun', 'applications', 'gardée', 9), (902, 'commun', 'mots', 'gardée', 64), (903, 'commun', 'emplacements', 'gardée', 10),
  (904, 'commun', 'elements', 'gardée', 148), (905, 'commun', 'hauts_faits', 'gardée', 33), (906, 'commun', 'recompenses', 'gardée', 21),
  (907, 'commun', 'baremes', 'gardée', 9), (908, 'commun', 'activites', 'gardée', 134), (909, 'commun', 'secret', 'gardée', 1),
  (910, 'commun', 'essais', 'gardée', 4), (911, 'commun', 'menage', 'gardée', 1),
  (912, 'court_circuit', 'mots', 'gardée', 64), (913, 'court_circuit', 'menage', 'gardée', 1),
  (916, 'lagon', 'pantheon_admin', 'gardée', 0),
  (917, 'vacances', 'mots', 'gardée', 64), (918, 'vacances', 'menage', 'gardée', 1), (919, 'public', 'snt_responses', 'gardée', 45),
  (1001, 'grand_oral', 'enseignants', 'Hello GO', 1), (1002, 'grand_oral', 'classes', 'Hello GO', 1),
  (1003, 'grand_oral', 'eleves', 'Hello GO', 9), (1004, 'grand_oral', 'sessions', 'Hello GO', 9), (1005, 'grand_oral', 'mots', 'Hello GO', 64)),
compte as (
  select p.*, (xpath('/row/n/text()', query_to_xml(format('select count(*) as n from %I.%I', p.schema_nom, p.table_nom), false, true, '')))[1]::text::bigint as maintenant
  from plan p where to_regclass(format('%I.%I', p.schema_nom, p.table_nom)) is not null
)
select schema_nom || '.' || table_nom as "Table", sort as "Sort", le_8_12 as "Le 8/12", maintenant as "Maintenant",
       case when sort = 'vidée' then case when maintenant = 0 then 'ok' else 'ÉCART' end else 'à comparer au bilan' end as "Verdict"
from compte
union all
select 'tables du plan introuvables', 'contrôle', null, count(*), case when count(*) = 0 then 'ok' else 'ÉCART' end
from plan where to_regclass(format('%I.%I', schema_nom, table_nom)) is null
union all
select 'fonctions go_ de Hello GO (public)', 'Hello GO', 24, count(*), 'à comparer (24 le 8/12)'
from pg_proc where pronamespace = 'public'::regnamespace and proname like 'go\_%'
order by 1;
