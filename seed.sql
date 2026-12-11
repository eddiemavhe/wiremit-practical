INSERT INTO customers (id, name) VALUES
    (1, 'Tariro'),
    (2, 'Nyasha'),
    (3, 'Kuda');

INSERT INTO recipients (id, name, customer_id) VALUES
    (1, 'Rudo', 1),
    (2, 'Tino', 1),
    (3, 'Tanaka', 2),
    (4, 'Chipo', 3);

INSERT INTO transfers
    (customer_id, recipient_id, amount_cents, fee_cents, status, created_at)
VALUES
    (1, 1, 5000, 200, 'PENDING', datetime('now', '-2 hours')),
    (1, 2, 10000, 300, 'PAID', datetime('now')),
    (1, 1, 2000, 200, 'FAILED', datetime('now', '-1 day')),
    (1, 2, 7500, 225, 'CANCELLED', datetime('now', '-3 days')),
    (1, 1, 3000, 200, 'PENDING', datetime('now', '-10 minutes')),
    (2, 3, 25000, 750, 'PAID', datetime('now')),
    (2, 3, 1000, 200, 'PAID', datetime('now', '-1 day')),
    (2, 3, 6670, 200, 'PENDING', datetime('now', '-3 hours')),
    (2, 3, 4000, 200, 'FAILED', datetime('now', '-2 days')),
    (2, 3, 100000, 3000, 'CANCELLED', datetime('now', '-1 month'));



