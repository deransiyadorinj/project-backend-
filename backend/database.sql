-- ============================================================
-- MADURAI TAMIL JI HOLIDAYS - MYSQL DATABASE SCHEMA
-- ============================================================

-- Create Database
CREATE DATABASE IF NOT EXISTS tamil_ji_holidays;
USE tamil_ji_holidays;

-- ============================================================
-- USERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('user', 'admin') DEFAULT 'user',
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- ADMINS TABLE (Separate admin accounts)
-- ============================================================
CREATE TABLE IF NOT EXISTS admins (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    role ENUM('super_admin', 'admin', 'manager') DEFAULT 'admin',
    is_active BOOLEAN DEFAULT TRUE,
    last_login TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TOUR PACKAGES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS tour_packages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    slug VARCHAR(200) NOT NULL UNIQUE,
    description TEXT,
    destinations TEXT,
    duration_days INT NOT NULL,
    duration_nights INT NOT NULL,
    price_per_person DECIMAL(10, 2) NOT NULL,
    category ENUM('family', 'honeymoon', 'pilgrimage', 'corporate', 'weekend', 'north_india', 'south_india') NOT NULL,
    highlights TEXT,
    inclusions TEXT,
    exclusions TEXT,
    min_persons INT DEFAULT 1,
    max_persons INT DEFAULT 50,
    image_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    is_featured BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_slug (slug),
    INDEX idx_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- TOUR BOOKINGS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS tour_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_reference VARCHAR(20) NOT NULL UNIQUE,
    user_id INT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    trip_type ENUM('family_tour', 'honeymoon_package', 'pilgrimage_tour', 'corporate_travel', 'weekend_getaway', 'custom_tour') NOT NULL,
    from_location VARCHAR(200) NOT NULL,
    destination VARCHAR(200) NOT NULL,
    travel_date DATE NOT NULL,
    return_date DATE,
    passenger_count INT NOT NULL,
    vehicle_preference ENUM('any', 'sedan', 'innova', 'fortuner', 'tempo_traveller', 'mini_bus', 'luxury_coach', 'volvo_sleeper') DEFAULT 'any',
    special_requirements TEXT,
    tour_package_id INT NULL,
    estimated_cost DECIMAL(12, 2),
    final_cost DECIMAL(12, 2),
    status ENUM('pending', 'confirmed', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    payment_status ENUM('pending', 'partial', 'paid', 'refunded') DEFAULT 'pending',
    notes TEXT,
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (tour_package_id) REFERENCES tour_packages(id) ON DELETE SET NULL,
    INDEX idx_booking_ref (booking_reference),
    INDEX idx_user (user_id),
    INDEX idx_status (status),
    INDEX idx_travel_date (travel_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- VEHICLE BOOKINGS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS vehicle_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_reference VARCHAR(20) NOT NULL UNIQUE,
    user_id INT NULL,
    full_name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    vehicle_type ENUM('sedan', 'innova', 'fortuner', 'tempo_traveller', 'mini_bus', 'luxury_coach', 'super_luxury', 'volvo_sleeper', 'volvo_multi_axle') NOT NULL,
    rental_type ENUM('local', 'outstation_one_way', 'outstation_round_trip', 'full_day', 'airport_transfer', 'wedding_event') NOT NULL,
    pickup_location VARCHAR(200) NOT NULL,
    drop_location VARCHAR(200),
    pickup_date DATE NOT NULL,
    pickup_time TIME,
    passenger_count INT DEFAULT 1,
    estimated_km DECIMAL(10, 2),
    estimated_cost DECIMAL(12, 2),
    final_cost DECIMAL(12, 2),
    status ENUM('pending', 'confirmed', 'in_progress', 'completed', 'cancelled') DEFAULT 'pending',
    payment_status ENUM('pending', 'partial', 'paid', 'refunded') DEFAULT 'pending',
    additional_notes TEXT,
    admin_notes TEXT,
    driver_name VARCHAR(100),
    driver_phone VARCHAR(20),
    vehicle_number VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_booking_ref (booking_reference),
    INDEX idx_user (user_id),
    INDEX idx_status (status),
    INDEX idx_pickup_date (pickup_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- QUOTE REQUESTS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS quote_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NULL,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    destination VARCHAR(200) NOT NULL,
    group_size INT,
    travel_date DATE,
    description TEXT,
    estimated_budget DECIMAL(12, 2),
    quoted_price DECIMAL(12, 2),
    status ENUM('pending', 'quoted', 'accepted', 'rejected', 'expired') DEFAULT 'pending',
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_status (status),
    INDEX idx_phone (phone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- CONTACT MESSAGES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS contact_messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    phone VARCHAR(20) NOT NULL,
    email VARCHAR(100),
    subject ENUM('tour_enquiry', 'vehicle_rental', 'package_information', 'complaint_feedback', 'other') NOT NULL,
    message TEXT NOT NULL,
    status ENUM('unread', 'read', 'replied', 'resolved', 'spam') DEFAULT 'unread',
    admin_reply TEXT,
    replied_at TIMESTAMP NULL,
    replied_by INT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_status (status),
    INDEX idx_subject (subject)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- BOOKING STATUS HISTORY TABLE (Track status changes)
-- ============================================================
CREATE TABLE IF NOT EXISTS booking_status_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    booking_type ENUM('tour', 'vehicle') NOT NULL,
    booking_id INT NOT NULL,
    old_status VARCHAR(50),
    new_status VARCHAR(50) NOT NULL,
    changed_by INT NULL,
    change_reason TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_booking (booking_type, booking_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- EMAIL LOGS TABLE (Track sent emails)
-- ============================================================
CREATE TABLE IF NOT EXISTS email_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    recipient_email VARCHAR(100) NOT NULL,
    email_type ENUM('booking_confirmation', 'booking_update', 'password_reset', 'welcome', 'quote_response', 'contact_reply') NOT NULL,
    subject VARCHAR(200) NOT NULL,
    body TEXT,
    status ENUM('pending', 'sent', 'failed') DEFAULT 'pending',
    error_message TEXT,
    sent_at TIMESTAMP NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_recipient (recipient_email),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================
-- INSERT DEFAULT ADMIN ACCOUNT
-- Password: admin123 (bcrypt hashed)
-- ============================================================
INSERT INTO admins (full_name, email, password_hash, role) VALUES
('Super Admin', 'admin@tamiljiholidays.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4.qO.aF0B7R8.nvm', 'super_admin');

-- ============================================================
-- INSERT SAMPLE TOUR PACKAGES
-- ============================================================
INSERT INTO tour_packages (name, slug, description, destinations, duration_days, duration_nights, price_per_person, category, highlights, min_persons, max_persons, is_featured) VALUES
('Kerala Backwaters & Munnar Special', 'kerala-backwaters-munnar', 'Explore serene backwaters on a houseboat, misty tea gardens of Munnar and colonial charm of Kochi in one beautiful journey.', 'Alleppey, Munnar, Kochi', 4, 3, 8500.00, 'south_india', 'Houseboat Stay, Tea Estate, Kathakali Show, Spice Garden', 2, 6, TRUE),
('Ooty, Kodaikanal & Coorg Tour', 'ooty-kodaikanal-coorg', 'The Nilgiri Queen, Kodais Silver Cascade and Coogs misty coffee estates come together in one unforgettable hill escape.', 'Ooty, Kodaikanal, Coorg', 3, 2, 5500.00, 'family', 'Toy Train, Boat House, Rose Garden, Coffee Plantation', 4, 8, TRUE),
('Rameshwaram & Dhanushkodi Tour', 'rameshwaram-dhanushkodi', 'A sacred journey to the holy Rameshwaram temple, the 22 theerthams, and the mystical ruins of Dhanushkodi at lands end.', 'Rameshwaram, Dhanushkodi', 2, 1, 2800.00, 'pilgrimage', 'Temple Darshan, 22 Theerthams, Pamban Bridge, Adams Bridge', 1, 50, TRUE),
('Kerala Honeymoon Paradise', 'kerala-honeymoon', 'A romantic escape through Keralas most enchanting destinations with private houseboat stay, flower decoration and candle dinner.', 'Munnar, Thekkady, Alleppey', 5, 4, 18000.00, 'honeymoon', 'Private Houseboat, Candle Dinner, Couple Spa, Sunset Cruise', 2, 2, TRUE),
('Tirupati Balaji Darshan Special', 'tirupati-balaji', 'Hassle-free Tirupati darshan with confirmed e-tickets, comfortable vehicle and accommodation assistance.', 'Tirupati, Tirumala', 1, 0, 3500.00, 'pilgrimage', 'E-Ticket Booking, Laddu Prasad, Temple Guide, Round Trip', 1, 50, TRUE),
('Rajasthan Golden Triangle Tour', 'rajasthan-golden-triangle', 'Witness the eternal Taj Mahal, royal forts, colorful bazaars of Jaipur and the romantic lakes of Udaipur in one grand tour.', 'Delhi, Agra, Jaipur, Udaipur', 8, 7, 22000.00, 'north_india', 'Taj Mahal, Amer Fort, Lake Palace, Camel Safari', 2, 10, TRUE),
('Kanyakumari Sunrise Experience', 'kanyakumari-sunrise', 'Witness the tri-ocean confluence at Indias southernmost tip. Experience stunning sunrises, the Vivekananda Rock Memorial and Thiruvalluvar Statue.', 'Kanyakumari, Vivekananda Rock', 2, 1, 3200.00, 'south_india', 'Sunrise View, Vivekananda Rock, Padmanabhapuram, Aarti Ceremony', 2, 10, FALSE),
('Char Dham Yatra Package', 'char-dham-yatra', 'Embark on the most sacred pilgrimage circuit of Hinduism. Complete Char Dham darshan with all logistics, priest guidance and accommodation.', 'Yamunotri, Gangotri, Kedarnath, Badrinath', 12, 11, 35000.00, 'pilgrimage', '4 Sacred Dhams, Ganga Aarti, Holy Dip, Priest Guide', 1, 50, TRUE),
('Kashmir Paradise Honeymoon', 'kashmir-honeymoon', 'Experience the heaven on earth with a romantic Kashmir getaway - shikara rides on Dal Lake, snow-capped Gulmarg and scenic Pahalgam valleys.', 'Srinagar, Gulmarg, Pahalgam', 6, 5, 28000.00, 'honeymoon', 'Dal Lake Shikara, Gulmarg Gondola, Houseboat Stay, Snow View', 2, 2, TRUE),
('Andaman Island Adventure', 'andaman-adventure', 'Pristine white beaches, crystal-clear waters, vibrant coral reefs and lush forests - Andaman offers an unforgettable tropical escape.', 'Port Blair, Havelock, Neil Island', 5, 4, 25000.00, 'family', 'Radhanagar Beach, Scuba Diving, Glass Bottom Boat, Cellular Jail', 2, 8, FALSE);

-- ============================================================
-- CREATE VIEWS FOR ADMIN DASHBOARD
-- ============================================================

-- View for dashboard statistics
CREATE OR REPLACE VIEW dashboard_stats AS
SELECT
    (SELECT COUNT(*) FROM tour_bookings WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS tour_bookings_30d,
    (SELECT COUNT(*) FROM vehicle_bookings WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS vehicle_bookings_30d,
    (SELECT COUNT(*) FROM quote_requests WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS quotes_30d,
    (SELECT COUNT(*) FROM contact_messages WHERE status = 'unread') AS unread_messages,
    (SELECT COUNT(*) FROM users WHERE created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS new_users_30d,
    (SELECT COALESCE(SUM(estimated_cost), 0) FROM tour_bookings WHERE status IN ('confirmed', 'completed') AND created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS tour_revenue_30d,
    (SELECT COALESCE(SUM(estimated_cost), 0) FROM vehicle_bookings WHERE status IN ('confirmed', 'completed') AND created_at >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS vehicle_revenue_30d;

-- View for recent bookings
CREATE OR REPLACE VIEW recent_bookings AS
SELECT 'tour' AS type, id, booking_reference, full_name, phone, destination, travel_date AS date, status, created_at
FROM tour_bookings
UNION ALL
SELECT 'vehicle' AS type, id, booking_reference, full_name, phone, pickup_location AS destination, pickup_date AS date, status, created_at
FROM vehicle_bookings
ORDER BY created_at DESC
LIMIT 20;
