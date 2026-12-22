-- Load ledger.sql first. Optionally load edge_cases.sql before this query.
-- Group posted refunds before joining to keep one row per settled payment.
WITH posted_refunds AS (
    SELECT payment_id, SUM(amount_cents) AS posted_refund_cents
    FROM refunds
    WHERE status = 'posted'
    GROUP BY payment_id
),
payment_net AS (
    SELECT
        p.merchant,
        p.id AS payment_id,
        p.settled_at,
        p.amount_cents AS gross_cents,
        COALESCE(r.posted_refund_cents, 0) AS posted_refund_cents,
        p.amount_cents - COALESCE(r.posted_refund_cents, 0) AS net_cents
    FROM payments AS p
    LEFT JOIN posted_refunds AS r ON r.payment_id = p.id
    WHERE p.status = 'settled'
)
-- Each merchant starts at zero. Break UTC timestamp ties by payment ID.
-- Refunds are attributed to the original payment, regardless of posting time.
SELECT
    merchant,
    payment_id,
    gross_cents,
    posted_refund_cents,
    net_cents,
    SUM(net_cents) OVER (
        PARTITION BY merchant
        ORDER BY settled_at, payment_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_net_cents
FROM payment_net
ORDER BY merchant, settled_at, payment_id;
