USE it_helpdesk;

INSERT INTO app_users (first_name, last_name, email, department, role)
VALUES
('Maya', 'Chen', 'maya.chen@example.com', 'Marketing', 'employee'),
('Jordan', 'Smith', 'jordan.smith@example.com', 'Engineering', 'employee'),
('Avery', 'Johnson', 'avery.johnson@example.com', 'IT', 'technician'),
('Sam', 'Rivera', 'sam.rivera@example.com', 'IT', 'technician'),
('Taylor', 'Brooks', 'taylor.brooks@example.com', 'Operations', 'admin');

INSERT INTO equipment (asset_tag, device_type, brand, model, serial_number, status, purchase_date)
VALUES
('LT-1001', 'Laptop', 'Dell', 'Latitude 5440', 'SN-D-1001', 'assigned', '2024-08-12'),
('LT-1002', 'Laptop', 'Lenovo', 'ThinkPad T14', 'SN-L-1002', 'available', '2024-09-15'),
('MN-2001', 'Monitor', 'HP', 'E24 G5', 'SN-H-2001', 'available', '2023-11-20'),
('PH-3001', 'Phone', 'Apple', 'iPhone 13', 'SN-A-3001', 'assigned', '2023-07-05'),
('DK-4001', 'Docking Station', 'Dell', 'WD19S', 'SN-DK-4001', 'repair', '2022-05-19');

INSERT INTO device_assignments (user_id, equipment_id, notes)
VALUES
(1, 1, 'Laptop assigned during onboarding.'),
(2, 4, 'Company phone assigned for on-call rotation.');

INSERT INTO tickets (user_id, technician_id, title, description, category, priority, status)
VALUES
(1, 3, 'Laptop will not connect to Wi-Fi', 'User reports that their laptop sees the network but fails to connect.', 'network', 'high', 'in_progress'),
(2, NULL, 'Password reset needed', 'User forgot password and cannot access email.', 'account', 'medium', 'open'),
(1, 4, 'Monitor flickering', 'External monitor flickers when connected through docking station.', 'hardware', 'medium', 'open');

INSERT INTO ticket_notes (ticket_id, author_id, note, note_type)
VALUES
(1, 3, 'Confirmed user can connect to hotspot but not corporate Wi-Fi.', 'troubleshooting'),
(1, 3, 'Next step is to forget network profile and reinstall wireless driver.', 'troubleshooting'),
(2, 4, 'Need to verify user identity before resetting password.', 'internal');