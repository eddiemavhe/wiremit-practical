-- 1. Pending transfers older than one hour, with both names
SELECT t.id, c.name AS customer_name, r.name AS recipient_name,
       t.amount_cents, t.created_at
FROM transfers AS t
JOIN customers AS c ON c.id = t.customer_id
JOIN recipients AS r ON r.id = t.recipient_id
WHERE t.status = 'PENDING'
  AND t.created_at < datetime('now', '-1 hour')
ORDER BY t.created_at, t.id;

-- 2. This month's amounts and fees per customer, highest amount first
SELECT c.id, c.name, SUM(t.amount_cents) AS total_amount_cents,
       SUM(t.fee_cents) AS total_fees_cents
FROM transfers AS t
JOIN customers AS c ON c.id = t.customer_id
WHERE t.created_at >= datetime('now', 'start of month')
  AND t.created_at < datetime('now', 'start of month', '+1 month')
GROUP BY c.id, c.name
ORDER BY total_amount_cents DESC, c.id;

-- 3. Customers who have never made a transfer
SELECT c.id, c.name
FROM customers AS c
WHERE NOT EXISTS (
    SELECT 1 FROM transfers AS t WHERE t.customer_id = c.id
)
ORDER BY c.id;



