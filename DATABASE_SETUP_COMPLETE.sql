-- Complete Database Setup Script for VAPSI
-- Run this script to create all necessary tables

-- Create database if it doesn't exist
CREATE DATABASE IF NOT EXISTS vapsi_db;
USE vapsi_db;

-- User table for authentication
CREATE TABLE IF NOT EXISTS user (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    INDEX idx_email (email)
);

-- Register table for missing persons
CREATE TABLE IF NOT EXISTS Register(
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    gender VARCHAR(20),
    age INT,
    Description VARCHAR(255),  -- Note: Capitalized D to match existing schema
    primary_photo VARCHAR(255),
    additional_photos VARCHAR(255),
    last_seen_date VARCHAR(20),
    last_seen_time VARCHAR(20),
    last_seen_location VARCHAR(255),
    reporter_name VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    relationship VARCHAR(50),
    INDEX idx_name (first_name, last_name),
    INDEX idx_email (email)
);

-- Sighting table for reported sightings
CREATE TABLE IF NOT EXISTS sighting (
    id INT AUTO_INCREMENT PRIMARY KEY,
    person_name VARCHAR(255),
    sighting_datetime DATETIME NOT NULL,
    location TEXT NOT NULL,
    description TEXT NOT NULL,
    photo_path VARCHAR(500),
    reporter_name VARCHAR(255),
    email VARCHAR(255),
    INDEX idx_datetime (sighting_datetime),
    INDEX idx_location (location(100))
);

-- Register-Sighting matches table
CREATE TABLE IF NOT EXISTS register_sighting_matches (
    id INT AUTO_INCREMENT PRIMARY KEY,
    register_id INT NOT NULL,
    sighting_id INT NOT NULL,
    similarity_score FLOAT NOT NULL,
    UNIQUE KEY unique_match (register_id, sighting_id),
    FOREIGN KEY (register_id) REFERENCES Register(id) ON DELETE CASCADE,
    FOREIGN KEY (sighting_id) REFERENCES sighting(id) ON DELETE CASCADE,
    INDEX idx_register (register_id),
    INDEX idx_sighting (sighting_id),
    INDEX idx_similarity (similarity_score DESC)
);

-- Verify tables created
SHOW TABLES;

-- Display table structures
DESCRIBE user;
DESCRIBE Register;
DESCRIBE sighting;
DESCRIBE register_sighting_matches;

