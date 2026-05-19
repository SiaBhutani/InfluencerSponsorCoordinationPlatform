from flask import Flask
from backend.models import *

app=None #initially none

def init_app():
    app=Flask(__name__) #object of flask
    app.debug=True
    app.config["SQLALCHEMY_DATABASE_URI"] ="sqlite:///InfluencerSponsor.sqlite3"
    app.app_context().push() #Direct access app to database
    db.init_app(app)
    print("Influencer and Sponser application started.....")
    return app

app=init_app()
from backend.controllers import *

if __name__ == "__main__":
    app.run()
