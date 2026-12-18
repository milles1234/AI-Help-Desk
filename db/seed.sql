-- Seed 12 sample employees (including E101, E102, HR, and IT Admin)
INSERT INTO employees (employee_id, name, department, manager_id, email, phone, salary, role) VALUES
    ('E100', 'Priya Nair',      'Executive',   NULL,   'priya.nair@company.com',      '+91-9876500100', 2400000.00, 'hr'),
    ('E101', 'Aarav Sharma',    'Engineering', 'E105', 'aarav.sharma@company.com',    '+91-9876500101', 1450000.00, 'employee'),
    ('E102', 'Meera Iyer',      'Product',     'E106', 'meera.iyer@company.com',      '+91-9876500102', 1600000.00, 'employee'),
    ('E103', 'Rohan Verma',     'People Ops',  'E100', 'rohan.verma@company.com',     '+91-9876500103', 1350000.00, 'hr'),
    ('E104', 'Kavita Menon',    'IT Security', 'E100', 'kavita.menon@company.com',    '+91-9876500104', 1500000.00, 'it_admin'),
    ('E105', 'Vikram Patel',    'Engineering', 'E100', 'vikram.patel@company.com',    '+91-9876500105', 2100000.00, 'employee'),
    ('E106', 'Ananya Rao',      'Product',     'E100', 'ananya.rao@company.com',      '+91-9876500106', 1950000.00, 'employee'),
    ('E107', 'Siddharth Joshi', 'Engineering', 'E105', 'siddharth.joshi@company.com', '+91-9876500107', 1300000.00, 'employee'),
    ('E108', 'Neha Kulkarni',   'Design',      'E106', 'neha.kulkarni@company.com',   '+91-9876500108', 1400000.00, 'employee'),
    ('E109', 'Arjun Reddy',     'IT Support',  'E104', 'arjun.reddy@company.com',     '+91-9876500109', 1150000.00, 'it_admin'),
    ('E110', 'Divya Kapoor',    'Finance',     'E100', 'divya.kapoor@company.com',    '+91-9876500110', 1550000.00, 'employee'),
    ('E111', 'Karthik Das',     'People Ops',  'E100', 'karthik.das@company.com',     '+91-9876500111', 1250000.00, 'hr')
ON CONFLICT (employee_id) DO NOTHING;

-- Seed leave balances
INSERT INTO leave_balances (employee_id, leave_type, total, used) VALUES
    ('E100', 'casual', 12, 2), ('E100', 'sick', 10, 0), ('E100', 'earned', 18, 4),
    ('E101', 'casual', 12, 4), ('E101', 'sick', 10, 2), ('E101', 'earned', 15, 5),
    ('E102', 'casual', 12, 5), ('E102', 'sick', 10, 1), ('E102', 'earned', 15, 3),
    ('E103', 'casual', 12, 3), ('E103', 'sick', 10, 1), ('E103', 'earned', 15, 2),
    ('E104', 'casual', 12, 1), ('E104', 'sick', 10, 0), ('E104', 'earned', 15, 5),
    ('E105', 'casual', 12, 6), ('E105', 'sick', 10, 2), ('E105', 'earned', 18, 8),
    ('E106', 'casual', 12, 2), ('E106', 'sick', 10, 3), ('E106', 'earned', 18, 6),
    ('E107', 'casual', 12, 0), ('E107', 'sick', 10, 1), ('E107', 'earned', 15, 0),
    ('E108', 'casual', 12, 4), ('E108', 'sick', 10, 2), ('E108', 'earned', 15, 4),
    ('E109', 'casual', 12, 3), ('E109', 'sick', 10, 0), ('E109', 'earned', 15, 3),
    ('E110', 'casual', 12, 5), ('E110', 'sick', 10, 2), ('E110', 'earned', 15, 7),
    ('E111', 'casual', 12, 1), ('E111', 'sick', 10, 1), ('E111', 'earned', 15, 2)
ON CONFLICT (employee_id, leave_type) DO NOTHING;

-- Seed IT assets
INSERT INTO it_assets (employee_id, device_type, model, serial_number) VALUES
    ('E100', 'laptop',  'MacBook Pro 16 M3 Pro',    'SN-MBP16-E100'),
    ('E101', 'laptop',  'MacBook Pro 14 M3',        'SN-MBP14-E101'),
    ('E101', 'monitor', 'Dell UltraSharp 27 U2723QE','SN-DELL27-E101'),
    ('E102', 'laptop',  'ThinkPad X1 Carbon Gen 11','SN-TPX1-E102'),
    ('E103', 'laptop',  'MacBook Air 15 M3',        'SN-MBA15-E103'),
    ('E104', 'laptop',  'ThinkPad P16s Gen 2',      'SN-TPP16-E104'),
    ('E105', 'laptop',  'MacBook Pro 16 M3 Max',    'SN-MBP16-E105'),
    ('E106', 'laptop',  'MacBook Pro 14 M3 Pro',    'SN-MBP14-E106'),
    ('E107', 'laptop',  'Dell XPS 15 9530',         'SN-DXPS15-E107'),
    ('E108', 'laptop',  'MacBook Pro 16 M3 Pro',    'SN-MBP16-E108'),
    ('E109', 'laptop',  'ThinkPad T14 Gen 4',       'SN-TPT14-E109'),
    ('E110', 'laptop',  'Dell Latitude 7440',       'SN-DLAT-E110'),
    ('E111', 'laptop',  'MacBook Air 13 M3',        'SN-MBA13-E111')
ON CONFLICT (serial_number) DO NOTHING;

-- Seed sample tickets
INSERT INTO tickets (ticket_id, employee_id, category, summary, priority, status) VALUES
    ('TKT-1001', 'E101', 'IT', 'Request Docker Desktop license approval for engineering laptop', 'medium', 'in_progress'),
    ('TKT-1002', 'E102', 'HR', 'Update emergency contact phone number in HR portal', 'low', 'resolved'),
    ('TKT-1003', 'E107', 'IT', 'VPN client certificate renewal error on macOS', 'high', 'open')
ON CONFLICT (ticket_id) DO NOTHING;
