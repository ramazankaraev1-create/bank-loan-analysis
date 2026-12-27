-- ШАГ 1. Общая картина: сколько кредитов и сколько из них проблемных
-- Статусы: A = закрыт, выплачен        B = закрыт, НЕ выплачен
--          C = идёт, платит нормально  D = идёт, есть долг
-- Проблемные кредиты: B и D

-- 1.1 Сколько всего кредитов
SELECT COUNT(*) AS loans_count
FROM loan;

-- 1.2 Сколько кредитов в каждом статусе
SELECT status,
       COUNT(*) AS loans_count
FROM loan
GROUP BY status;

-- 1.3 Сколько проблемных
SELECT COUNT(*) AS bad_loans
FROM loan
WHERE status IN ('B', 'D');

-- 1.4 Сумма, платёж и срок по статусам
SELECT status,
       COUNT(*)                AS loans_count,
       ROUND(AVG(amount))      AS avg_amount,
       ROUND(AVG(payments))    AS avg_payment,
       ROUND(AVG(duration), 1) AS avg_duration
FROM loan
GROUP BY status;
