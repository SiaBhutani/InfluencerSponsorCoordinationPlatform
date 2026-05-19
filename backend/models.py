from flask_sqlalchemy import SQLAlchemy

db=SQLAlchemy() #Instance of SQLAlchemy is created

class Admin(db.Model):
    __tablename__="admin"
    id=db.Column(db.Integer,primary_key=True)
    email=db.Column(db.String,nullable=False)
    full_name=db.Column(db.String,nullable=False)
    user_name=db.Column(db.String,unique=True,nullable=False)
    pwd=db.Column(db.String,nullable=False)

class Sponsor(db.Model):
    __tablename__ = "sponsor"
    id=db.Column(db.Integer,primary_key=True)
    email=db.Column(db.String,nullable=False)
    full_name=db.Column(db.String,nullable=False)
    user_name=db.Column(db.String,unique=True,nullable=False)
    pwd=db.Column(db.String,nullable=False)
    flagged=db.Column(db.Integer,nullable=False,default=0)
    campaigns=db.relationship("Campaigns",backref="sponsor")
    campaign_request=db.relationship("Campaign_Request",backref="sponsor")
    ad_request=db.relationship("Ad_Request",backref="sponsor")

class Campaigns(db.Model):
    __tablename__ = "campaigns"
    id=db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String,nullable=False)
    s_user_id=db.Column(db.Integer,db.ForeignKey("sponsor.id"),nullable=False)
    i_user_id=db.Column(db.Integer,db.ForeignKey("influencer.id"),nullable=True)
    description=db.Column(db.String,nullable=False)
    start_date=db.Column(db.Date,nullable=False)
    end_date=db.Column(db.Date,nullable=False)
    budget=db.Column(db.Integer,nullable=False)
    visibility=db.Column(db.String,nullable=False)
    campaign_request=db.relationship("Campaign_Request",backref="campaigns")
    ad_request=db.relationship("Ad_Request",backref="campaigns")

class Influencer(db.Model):
    __tablename__ = "influencer"
    id=db.Column(db.Integer,primary_key=True)
    email=db.Column(db.String,nullable=False)
    full_name=db.Column(db.String,nullable=False)
    user_name=db.Column(db.String,unique=True,nullable=False)
    pwd=db.Column(db.String,nullable=False)
    category=db.Column(db.String,nullable=False)
    reach=db.Column(db.String,nullable=False)
    flagged=db.Column(db.Integer,nullable=False,default=0)
    campaigns=db.relationship("Campaigns",backref="influencer")
    campaign_request=db.relationship("Campaign_Request",backref="influencer")
    ad_request=db.relationship("Ad_Request",backref="influencer")

class Campaign_Request(db.Model):
    __tablename__ ="campaign_request"
    id=db.Column(db.Integer,primary_key=True)
    s_user_id=db.Column(db.Integer,db.ForeignKey("sponsor.id"),nullable=False)
    i_user_id=db.Column(db.Integer,db.ForeignKey("influencer.id"),nullable=True)
    campaign_id=db.Column(db.Integer,db.ForeignKey("campaigns.id"),nullable=False)
    name=db.Column(db.String,nullable=False)
    message=db.Column(db.String,nullable=False)
    payment=db.Column(db.Integer,nullable=False)
    status=db.Column(db.Integer,nullable=False,default=0)

class Ad_Request(db.Model):
    __tablename__="ad_request"
    id=db.Column(db.Integer,primary_key=True)
    s_user_id=db.Column(db.Integer,db.ForeignKey("sponsor.id"),nullable=False)
    i_user_id=db.Column(db.Integer,db.ForeignKey("influencer.id"),nullable=True)
    campaign_id=db.Column(db.Integer,db.ForeignKey("campaigns.id"),nullable=False)
    name=db.Column(db.String,nullable=False)
    message=db.Column(db.String,nullable=False)
    status=db.Column(db.Integer,nullable=False,default=0)