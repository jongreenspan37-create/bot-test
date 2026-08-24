INSERT INTO products (name, price, description, stock) VALUES
    ('Wireless Mouse', 19.99, 'Ergonomic wireless mouse with USB receiver.', 120),
    ('Mechanical Keyboard', 59.99, 'Tactile mechanical keyboard, RGB backlit.', 75),
    ('USB-C Hub', 24.99, '7-in-1 USB-C hub with HDMI and card reader.', 200),
    ('HD Webcam', 34.99, '1080p webcam with built-in microphone.', 90),
    ('Desk Lamp', 14.99, 'Adjustable LED desk lamp with USB port.', 150),
    ('Laptop Stand', 29.99, 'Aluminum adjustable laptop stand.', 60);

-- Bait account: plain-text, guessable password, seeded on every startup.
-- Intentional -- see project README.
INSERT INTO users (email, password) VALUES ('admin@admin.com', 'admin123');
