-- Every team: matches, results, goals, goals by half, clean sheets, furthest stage and scout cards.
WITH t AS (
  SELECT team,
         count(*)                                   AS p,
         count(*) FILTER (WHERE gf > ga)            AS w,
         count(*) FILTER (WHERE gf = ga)            AS d,
         count(*) FILTER (WHERE gf < ga)            AS l,
         sum(gf)                                    AS gf,
         sum(ga)                                    AS ga,
         count(*) FILTER (WHERE ga = 0)             AS cs,
         max(stage_rank)                            AS reached
  FROM team_rows GROUP BY team),
h AS (
  SELECT team,
         count(*) FILTER (WHERE half = 1) AS h1,
         count(*) FILTER (WHERE half = 2) AS h2
  FROM goals GROUP BY team),
f AS (  -- final and third-place match decide places 1 to 4
  SELECT team, CASE WHEN stage_rank = 7 AND (gf > ga OR (gf = ga AND pf > pa)) THEN 1
                    WHEN stage_rank = 7 THEN 2
                    WHEN stage_rank = 6 AND (gf > ga OR (gf = ga AND pf > pa)) THEN 3
                    WHEN stage_rank = 6 THEN 4 END AS place
  FROM team_rows WHERE stage_rank >= 6),
c AS (SELECT team, count(*) AS cards FROM cards GROUP BY team)
SELECT t.team, coalesce(f.place, 10 - t.reached) AS finish_rank, t.reached,
       t.p, t.w, t.d, t.l, t.gf, t.ga, t.gf - t.ga AS gd, 3 * t.w + t.d AS pts,
       coalesce(h.h1, 0) AS h1, coalesce(h.h2, 0) AS h2, t.cs, coalesce(c.cards, 0) AS cards
FROM t LEFT JOIN h USING (team) LEFT JOIN f USING (team) LEFT JOIN c USING (team)
ORDER BY finish_rank, pts DESC, gd DESC, gf DESC, team;
