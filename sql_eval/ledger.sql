-- Fictional checkout ledger. All amounts use integer cents. Timestamps use UTC.
PRAGMA foreign_keys = ON;
CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    merchant TEXT NOT NULL,
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    status TEXT NOT NULL CHECK (status IN ('settled', 'pending')),
    settled_at TEXT,
    CHECK ((status = 'settled') = (settled_at IS NOT NULL))
);
CREATE TABLE refunds (
    id INTEGER PRIMARY KEY,
    payment_id INTEGER NOT NULL REFERENCES payments(id),
    amount_cents INTEGER NOT NULL CHECK (amount_cents > 0),
    status TEXT NOT NULL CHECK (status IN ('posted', 'pending', 'failed'))
);

INSERT INTO payments VALUES
    (1, 'Atlas', 10000, 'settled', '2025-12-01 00:00:00'),
    (2, 'Birch',  4000, 'settled', '2025-12-14 18:08:11'),
    (3, 'Atlas',  2400, 'settled', '2025-12-24 09:41:00'),
    (4, 'Birch',  1500, 'pending', NULL),
    (5, 'Birch',  6500, 'settled', '2025-11-30 23:59:59');

INSERT INTO refunds VALUES
    (101, 1, 2000, 'posted'),
    (102, 2,  500, 'posted'),
    (103, 2,  750, 'pending'),
    (104, 1,  500, 'failed');
