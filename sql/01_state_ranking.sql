WITH state_avg AS (
    SELECT
        h.state,
        ROUND(AVG(r.excess_readmission_ratio)::numeric, 4) AS avg_excess_ratio,
        COUNT(DISTINCT h.facility_id) AS hospital_count,
        ROUND(AVG(r.predicted_readmission_rate)::numeric, 2) AS avg_predicted_rate
    FROM readmissions r
    JOIN hospitals h ON r.facility_id = h.facility_id
    WHERE r.excess_readmission_ratio IS NOT NULL
    GROUP BY h.state
),
national_avg AS (
    SELECT ROUND(AVG(excess_readmission_ratio)::numeric, 4) AS national_ratio
    FROM readmissions
    WHERE excess_readmission_ratio IS NOT NULL
)
SELECT
    s.state,
    s.avg_excess_ratio,
    n.national_ratio,
    ROUND((s.avg_excess_ratio - n.national_ratio)::numeric, 4) AS diff_from_national,
    s.hospital_count,
    s.avg_predicted_rate,
    RANK() OVER (ORDER BY s.avg_excess_ratio DESC) AS rank
FROM state_avg s
CROSS JOIN national_avg n
ORDER BY rank;