# models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    photos = db.relationship("Photo", backref="owner")

class Photo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    url = db.Column(db.String(255))
    status = db.Column(db.String(50))  # pending / approved
    aircraft = db.Column(db.String(100))
    airport = db.Column(db.String(100))
    date_taken = db.Column(db.Date)
    comments = db.relationship("Comment", backref="photo")

class Comment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    photo_id = db.Column(db.Integer, db.ForeignKey("photo.id"))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"))
    text = db.Column(db.String(255))