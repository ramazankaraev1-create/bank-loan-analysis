-- ШАГ 3. Ищем, чем проблемные кредиты отличались ещё до выдачи
-- Сначала выполни 02_loan_features.sql
-- is_bad = 1 у проблемных и 0 у остальных, поэтому
-- SUM(is_bad) = число проблемных, AVG(is_bad) = их доля

-- 3.1 Уходил ли счёт в минус до кредита
SELECT was_negative,
       COUNT(*)                     AS loans_count,
       SUM(is_bad)                  AS bad_loans,
       ROUND(100.0 * AVG(is_bad), 1) AS bad_percent
FROM loan_features
GROUP BY was_negative;

-- 3.2 Размер ежемесячного платежа
SELECT CASE WHEN payments < 2000 THEN '1. до 2000'
            WHEN payments < 4000 THEN '2. 2000-3999'
            WHEN payments < 6000 THEN '3. 4000-5999'
            ELSE '4. 6000 и больше' END AS payment_group,
       COUNT(*)                     AS loans_count,
       SUM(is_bad)                  AS bad_loans,
       ROUND(100.0 * AVG(is_bad), 1) AS bad_percent
FROM loan_features
GROUP BY payment_group
ORDER BY payment_group;

-- 3.3 Срок кредита (почти не влияет, и это тоже результат)
SELECT duration,
       COUNT(*)                     AS loans_count,
       SUM(is_bad)                  AS bad_loans,
       ROUND(100.0 * AVG(is_bad), 1) AS bad_percent
FROM loan_features
GROUP BY duration
ORDER BY duration;

-- 3.4 Группы риска: каждый кредит попадает ровно в одну
SELECT CASE WHEN was_negative = 1 THEN '1. Был минус на счёте'
            WHEN payments >= 6000 THEN '2. Минуса не было, платёж 6000+'
            ELSE '3. Минуса не было, платёж до 6000' END AS risk_group,
       COUNT(*)                     AS loans_count,
       SUM(is_bad)                  AS bad_loans,
       ROUND(100.0 * AVG(is_bad), 1) AS bad_percent
FROM loan_features
GROUP BY risk_group
ORDER BY risk_group;

-- 3.5 Регионы, где доля проблемных выше 12%
-- WHERE отбирает строки ДО группировки, HAVING отбирает группы ПОСЛЕ
SELECT region,
       COUNT(*)                     AS loans_count,
       SUM(is_bad)                  AS bad_loans,
       ROUND(100.0 * AVG(is_bad), 1) AS bad_percent
FROM loan_features
GROUP BY region
HAVING AVG(is_bad) > 0.12
ORDER BY bad_percent DESC;
