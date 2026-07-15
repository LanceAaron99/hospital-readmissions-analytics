
##Do hospitals with better patient satisfaction have lower readmissions?

psql -U postgres -d hospital_readmissions -c "
WITH satisfaction_avg AS (
    SELECT
        facility_id,
        ROUND(AVG(answer_percent)::numeric, 2) AS avg_satisfaction_score,
        ROUND(AVG(response_rate_percent)::numeric, 2) AS avg_response_rate
    FROM satisfaction
    WHERE answer_percent IS NOT NULL
    GROUP BY facility_id
),
readmission_avg AS (
    SELECT
        facility_id,
        ROUND(AVG(excess_readmission_ratio)::numeric, 4) AS avg_excess_ratio
    FROM readmissions
    WHERE excess_readmission_ratio IS NOT NULL
    GROUP BY facility_id
)
SELECT
    h.state,
    h.facility_name,
    s.avg_satisfaction_score,
    r.avg_excess_ratio,
    CASE
        WHEN s.avg_satisfaction_score >= 70 AND r.avg_excess_ratio < 1.0 THEN 'High Satisfaction, Low Readmissions'
        WHEN s.avg_satisfaction_score >= 70 AND r.avg_excess_ratio >= 1.0 THEN 'High Satisfaction, High Readmissions'
        WHEN s.avg_satisfaction_score < 70  AND r.avg_excess_ratio < 1.0 THEN 'Low Satisfaction, Low Readmissions'
        ELSE 'Low Satisfaction, High Readmissions'
    END AS performance_segment
FROM satisfaction_avg s
JOIN readmission_avg r ON s.facility_id = r.facility_id
JOIN hospitals h ON s.facility_id = h.facility_id
ORDER BY r.avg_excess_ratio DESC
LIMIT 20;
"