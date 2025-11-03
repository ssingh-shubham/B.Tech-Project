-- Table for Sighting Reports
CREATE TABLE IF NOT EXISTS sighting (
    id INT AUTO_INCREMENT PRIMARY KEY,
    person_name VARCHAR(255),
    sighting_datetime DATETIME NOT NULL,
    location TEXT NOT NULL,
    description TEXT NOT NULL,
    photo_path VARCHAR(500),
    reporter_name VARCHAR(255),
    email VARCHAR(255)
);

SELECT * FROM sighting;









