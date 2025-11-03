from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class MissingPerson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    last_seen = db.Column(db.String(100))
    photo_url = db.Column(db.String(255))

class Sighting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    person_name = db.Column(db.String(100))
    location = db.Column(db.String(150))
    date_time = db.Column(db.String(50))
    description = db.Column(db.Text)


class Register(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    physicalDescription = db.Column(db.Text, nullable=True)  
    primary_photo = db.Column(db.String(255), nullable=True)
    additional_photos = db.Column(db.String(255), nullable=True)  
    last_seen_date = db.Column(db.String(20), nullable=True)
    last_seen_time = db.Column(db.String(20), nullable=True)
    last_seen_location = db.Column(db.String(255), nullable=True)
    reporter_name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    relationship = db.Column(db.String(50), nullable=True)
