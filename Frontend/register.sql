-- Table for Register-Sighting Matches
CREATE TABLE IF NOT EXISTS register_sighting_matches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    register_id INT NOT NULL,
    sighting_id INT NOT NULL,
    similarity_score FLOAT NOT NULL,
    UNIQUE KEY unique_match (register_id, sighting_id),
    FOREIGN KEY (register_id) REFERENCES Register(id) ON DELETE CASCADE,  -- Note: Register is capitalized
    FOREIGN KEY (sighting_id) REFERENCES sighting(id) ON DELETE CASCADE,
    INDEX idx_register (register_id),
    INDEX idx_sighting (sighting_id),
    INDEX idx_similarity (similarity_score DESC)
);

SELECT * FROM register_sighting_matches;
