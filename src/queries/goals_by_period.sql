-- Goals in each 15-minute period; added time counts in the period it was added to.
SELECT period, count(*) AS goals FROM goals GROUP BY period ORDER BY period;
