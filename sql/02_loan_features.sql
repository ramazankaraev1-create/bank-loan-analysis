-- ШАГ 2. Итоговая таблица: одна строка = один кредит
-- Берём только то, что банк знал ДО выдачи кредита (t.date < l.date).
-- Иначе мы бы "подглядывали" в будущее.
-- VIEW = сохранённый запрос, к которому можно обращаться как к таблице.

DROP VIEW IF EXISTS loan_features;

CREATE VIEW loan_features AS
SELECT l.loan_id,
       l.account_id,
       l.date     AS loan_date,
       l.amount,
       l.duration,
       l.payments,
       l.status,
       CASE WHEN l.status IN ('B', 'D') THEN 1 ELSE 0 END AS is_bad,
       d.region,
       d.avg_salary,
       COUNT(t.trans_id)        AS trans_before,
       ROUND(AVG(t.balance))    AS avg_balance_before,
       MIN(t.balance)           AS min_balance_before,
       CASE WHEN MIN(t.balance) < 0 THEN 1 ELSE 0 END AS was_negative
FROM loan l
JOIN account a    ON a.account_id = l.account_id
JOIN district d   ON d.district_id = a.district_id
LEFT JOIN trans t ON t.account_id = l.account_id
                 AND t.date < l.date
GROUP BY l.loan_id;

-- Проверка: должно остаться 682 кредита и 76 проблемных
SELECT COUNT(*)    AS loans_count,
       SUM(is_bad) AS bad_loans
FROM loan_features;
