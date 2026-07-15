
#Which conditions drive the most readmissions?

psql -U postgres -d hospital_readmissions -c "
WITH condition_stats AS (
    SELECT
        condition,
        COUNT(DISTINCT facility_id)                          AS hospital_count,
        ROUND(AVG(excess_readmission_ratio)::numeric, 4)    AS avg_excess_ratio,
        ROUND(AVG(predicted_readmission_rate)::numeric, 2)  AS avg_predicted_rate,
        ROUND(AVG(expected_readmission_rate)::numeric, 2)   AS avg_expected_rate,
        SUM(number_of_readmissions)                         AS total_readmissions
    FROM readmissions
    WHERE excess_readmission_ratio IS NOT NULL
    GROUP BY condition
),
national_avg AS (
    SELECT ROUND(AVG(excess_readmission_ratio)::numeric, 4) AS national_ratio
    FROM readmissions
    WHERE excess_readmission_ratio IS NOT NULL
)
SELECT
    c.condition,
    c.hospital_count,
    c.avg_excess_ratio,
    n.national_ratio,
    ROUND((c.avg_excess_ratio - n.national_ratio)::numeric, 4) AS diff_from_national,
    c.avg_predicted_rate,
    c.total_readmissions,
    RANK() OVER (ORDER BY c.avg_excess_ratio DESC) AS rank
FROM condition_stats c
CROSS JOIN national_avg n
ORDER BY rank;
"