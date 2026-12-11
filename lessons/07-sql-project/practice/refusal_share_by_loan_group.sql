-- Лабораторная 7: доля отказов по фиксированным диапазонам суммы кредита.
-- Числитель: action_taken = 3.
-- Знаменатель: action_taken входит в 1, 2 или 3.

WITH grouped AS (
    SELECT
        CASE
            WHEN loan_amount < 300000 THEN 'До 300000'
            WHEN loan_amount < 500000 THEN '300000–499999'
            WHEN loan_amount < 750000 THEN '500000–749999'
            WHEN loan_amount < 1000000 THEN '750000–999999'
            ELSE 'От 1000000'
        END AS loan_group,
        action_taken
    FROM decisions
    WHERE action_taken IN (1, 2, 3)
      AND loan_amount IS NOT NULL
),
summary AS (
    SELECT
        loan_group,
        COUNT(*) AS n,
        SUM(CASE WHEN action_taken = 3 THEN 1 ELSE 0 END) AS refusals,
        SUM(CASE WHEN action_taken IN (1, 2, 3) THEN 1 ELSE 0 END) AS denominator
    FROM grouped
    GROUP BY loan_group
)
SELECT
    loan_group,
    n,
    refusals,
    denominator,
    CAST(refusals AS REAL) / NULLIF(denominator, 0) AS refusal_share,
    100.0 * refusals / NULLIF(denominator, 0) AS refusal_percent
FROM summary
ORDER BY CASE loan_group
    WHEN 'До 300000' THEN 1
    WHEN '300000–499999' THEN 2
    WHEN '500000–749999' THEN 3
    WHEN '750000–999999' THEN 4
    WHEN 'От 1000000' THEN 5
END;
