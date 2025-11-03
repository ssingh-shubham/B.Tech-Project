CREATE TABLE Register(
    id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    gender VARCHAR(20),
    age INT,
    Description Varchar(255),
    primary_photo VARCHAR(255),
    additional_photos VARCHAR(255),
    last_seen_date VARCHAR(20),
    last_seen_time VARCHAR(20),
    last_seen_location VARCHAR(255),
    reporter_name VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    relationship VARCHAR(50)
);
select * from Register;





