-- Лабораторная 7: доля отказов по группам суммы кредита.
-- Параметры :q1, :q2 и :q3 передаются из Python после расчёта квартилей.
-- Числитель: action_taken = 3.
-- Знаменатель: action_taken входит в 1, 2 или 3.

WITH grouped AS (
    SELECT
        CASE
            WHEN loan_amount <= :q1 THEN 'до Q1'
            WHEN loan_amount <= :q2 THEN 'Q1–медиана'
            WHEN loan_amount <= :q3 THEN 'медиана–Q3'
            ELSE 'выше Q3'
        END AS loan_group,
        action_taken
    FROM decisions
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
    WHEN 'до Q1' THEN 1
    WHEN 'Q1–медиана' THEN 2
    WHEN 'медиана–Q3' THEN 3
    WHEN 'выше Q3' THEN 4
END;
