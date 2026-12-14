-- One row per team per match, from the desk's match reports (final scores only; a shoot-out counts as a draw).
CREATE OR REPLACE VIEW team_rows AS
SELECT id, stage_rank, home AS team, hs AS gf, aw AS ga, hp AS pf, ap AS pa FROM matches
UNION ALL
SELECT id, stage_rank, away AS team, aw AS gf, hs AS ga, ap AS pf, hp AS pa FROM matches;
