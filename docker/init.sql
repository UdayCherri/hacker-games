-- Initialize database with default categories
INSERT INTO category (name, description, color) VALUES
('Web', 'Web application security challenges', '#3B82F6'),
('Crypto', 'Cryptography and encryption challenges', '#10B981'),
('Reverse', 'Reverse engineering challenges', '#F59E0B'),
('Pwn', 'Binary exploitation challenges', '#EF4444'),
('Forensics', 'Digital forensics challenges', '#8B5CF6'),
('Misc', 'Miscellaneous challenges', '#6B7280');

-- Create an admin user (password: admin123)
INSERT INTO "user" (username, password_hash, is_admin) VALUES
('admin', 'scrypt:32768:8:1$PQrGvGcBWDqoSb72$46c2336e7e8e3e5e3b6a5b9b2f2b3b4b5b6b7b8b9babcbcbcbdcdcdcdcecececfdfdfdfdfe0e0e0e0f1f1f1f1f2f2f2f2', true);