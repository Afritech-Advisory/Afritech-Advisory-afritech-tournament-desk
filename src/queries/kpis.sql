-- The four headline numbers.
SELECT (SELECT count(*) FROM matches)                                  AS matches,
       (SELECT count(*) FROM goals)                                    AS goals,
       round((SELECT count(*) FROM goals) / (SELECT count(*) FROM matches), 2) AS per_match,
       (SELECT count(*) FROM cards)                                    AS cards;
