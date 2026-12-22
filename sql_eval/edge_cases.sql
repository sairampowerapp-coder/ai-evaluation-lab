-- Apply on top of ledger.sql. Add a payment on each side of the month boundary
-- and a second, legitimate refund of exactly the same amount for payment 1.
INSERT INTO payments VALUES
    (6, 'Birch', 3000, 'settled', '2026-01-01 00:00:00'),
    (7, 'Atlas',  500, 'settled', '2025-12-31 23:59:59');
INSERT INTO refunds VALUES
    (105, 1, 2000, 'posted'),
    (106, 7,  300, 'posted');
