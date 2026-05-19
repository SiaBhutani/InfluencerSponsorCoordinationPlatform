from flask import Flask,render_template,request
from flask import current_app as app
from .models import *
from datetime import datetime
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

@app.route("/",methods=["GET","POST"])
def login():
    if request.method == "POST":
        uname = request.form.get("uname")
        pwd = request.form.get("pwd")
        usr=Admin.query.filter_by(user_name=uname,pwd=pwd).first()
        
        if usr:
            sponsors_count = Sponsor.query.count()
            influencers_count = Influencer.query.count()
            campaigns_count = Campaigns.query.count()
            if not sponsors_count and not influencers_count and not campaigns_count:
                return render_template("admin_dashboard.html",user=0,
                                   sponsor=sponsors_count,influencer=influencers_count,campaign=campaigns_count)
            c_save_path=pie_chart()
            b_save_path=bar_chart()
            return render_template("admin_dashboard.html", chart_path=c_save_path,bar_chart_path=b_save_path,
                                   sponsor=sponsors_count,influencer=influencers_count,campaign=campaigns_count)
            # sponsors=Sponsor.query.all()
            # influencers=Influencer.query.all()
            # return render_template("admin_dashboard.html",name=usr.user_name,users=None,sponsors=sponsors,influencers=influencers)
        else:
            usr =Sponsor.query.filter_by(user_name=uname,pwd=pwd,flagged=0).first()
            if usr:
                active_campaign=fetch_active_campaigns(usr.id)
                return render_template("sponsor_dashboard.html",name=usr.user_name,id=usr.id,campaigns=active_campaign)
            else:
                usr=Influencer.query.filter_by(user_name=uname,pwd=pwd,flagged=0).first()
                if usr:
                    campaign_requests=Campaigns.query.filter_by(i_user_id=usr.id).all()
                    return render_template("influencer_dashboard.html",name=usr.user_name,id=usr.id,campaigns=campaign_requests)

            return render_template("login.html",validate=0)
            
    return render_template("login.html")

@app.route("/sregister",methods=["GET","POST"])  #it refers base url+/login
def sponsor_register():
    if request.method == "POST":
        email = request.form.get("email")
        full_name = request.form.get("full_name")
        uname = request.form.get("uname")
        pwd = request.form.get("pwd")
        # industry = request.form.get("industry")
        usr=Sponsor.query.filter_by(user_name=uname).first()
        if not usr:
            new_user=Sponsor(email=email,full_name=full_name,user_name=uname,pwd=pwd)
            db.session.add(new_user)
            db.session.commit()
            return render_template("login.html",msg="")
        else:
            return render_template("sponsor_register.html",msg="Sorry, User is already existed!!")
        
    return render_template("sponsor_register.html")

@app.route("/iregister",methods=["GET","POST"])  #it refers base url+/login
def influencer_register():
    if request.method == "POST":
        email = request.form.get("email")
        full_name = request.form.get("full_name")
        uname = request.form.get("uname")
        pwd = request.form.get("pwd")
        category=request.form.get("category")
        reach=request.form.get("reach")
        # industry = request.form.get("industry")
        usr=Influencer.query.filter_by(user_name=uname).first()
        if not usr:
            new_user=Influencer(email=email,full_name=full_name,user_name=uname,pwd=pwd,category=category,reach=reach)
            db.session.add(new_user)
            db.session.commit()
            return render_template("login.html",msg="")
        else:
            return render_template("influencer_register.html",msg="Sorry, User is already existed!!")
    return render_template("influencer_register.html")

@app.route("/sprofile/<int:id>",methods=["GET","POST"])
def sprofile(id):
    usr=Sponsor.query.filter_by(id=id).first()
    active_campaign=fetch_active_campaigns(usr.id)
    if request.method == "POST":
        # uname = request.form.get("uname")
        # pwd = request.form.get("pwd")
        
        
        return render_template("sponsor_dashboard.html",name=usr.user_name,id=usr.id,campaigns=active_campaign)
    return render_template("sponsor_dashboard.html",name=usr.user_name,id=usr.id,campaigns=active_campaign)

@app.route("/active_campaigns/<int:id>",methods=["GET","POST"])
def active_campaigns(id):
    camp=Campaigns.query.filter_by(s_user_id=id).first()
    if camp:
        active_campaigns=fetch_campaigns(id)
        return render_template("campaigns.html",id=id,campaigns=active_campaigns)
    # if request.method == "POST":
    #     # uname = request.form.get("uname")
    #     # pwd = request.form.get("pwd")
    return render_template("campaigns.html",id=id,campaigns=None)

def fetch_active_campaigns(id):
    campaign=Campaigns.query.filter_by(s_user_id=id).all()
    camp_list={}
    for camp in campaign:
        if camp.i_user_id:
            camp_list[camp.id]=[camp.name,camp.start_date,camp.end_date,camp.visibility]
    return camp_list

def fetch_campaigns(id):
    campaign=Campaigns.query.filter_by(s_user_id=id).all()
    camp_list={}
    for camp in campaign:
       
        camp_list[camp.id]=[camp.name,camp.description,camp.start_date,camp.end_date,camp.budget,camp.visibility]
    return camp_list

@app.route("/campaign/add/<int:id>",methods=["GET","POST"])
def new_campaign(id):
    if request.method=="POST":
        name=request.form.get("name")
        description=request.form.get("description")
        start_date_str=request.form.get("start_date")
        end_date_str=request.form.get("end_date")
        budget=request.form.get("budget")
        visibility=request.form.get("visibility")

        # Convert string dates to date objects
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()

        # Check if the campaign already exists
        existing_campaign = Campaigns.query.filter_by(
            name=name,
            description=description,
            start_date=start_date,
            end_date=end_date,
            budget=budget,
            visibility=visibility,
            s_user_id=id
        ).first()

        if existing_campaign:
            # Campaign already exists
            campaign_info = fetch_campaigns(id)
            return render_template("campaigns.html", id=id, campaigns=campaign_info, msg="Campaign already exists.")

        # Add new campaign
        campaign_obj = Campaigns(
            name=name,
            description=description,
            start_date=start_date,
            end_date=end_date,
            budget=budget,
            visibility=visibility,
            s_user_id=id
        )
        db.session.add(campaign_obj)
        db.session.commit()

        campaign_info = fetch_campaigns(id)
        return render_template("campaigns.html", id=campaign_obj.s_user_id, campaigns=campaign_info, msg="Campaign added successfully.")
    
    return render_template("campaign.html", id=id)

@app.route("/campaign/edit/<int:id>",methods=["GET","POST"])
def edit_campaign(id):
    if request.method=="POST":
        new_name=request.form.get("name")
        new_description=request.form.get("description")
        start_date_str=request.form.get("start_date")
        end_date_str=request.form.get("end_date")
        new_budget=request.form.get("budget")
        new_visibility=request.form.get("visibility")

        # Convert string dates to date objects
        new_start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        new_end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()

        campaign_obj = Campaigns.query.filter_by(s_user_id=id,name=new_name).first()
        campaign_obj.name=new_name
        campaign_obj.description=new_description
        campaign_obj.start_date=new_start_date
        campaign_obj.end_date=new_end_date
        campaign_obj.budget=new_budget
        campaign_obj.visibility=new_visibility
        db.session.commit()

        campaign_info = fetch_campaigns(id)
        return render_template("campaigns.html", id=campaign_obj.s_user_id, campaigns=campaign_info, msg="Campaign added successfully.")
    
    return render_template("campaign.html", id=id)

@app.route("/campaign/delete/<int:id>",methods=["GET","POST"])
def delete_campaign(id):
    if request.method=="POST":
        name=request.form.get("name")

        campaign_obj = Campaigns.query.filter_by(s_user_id=id,name=name).first()
        campaign_request=Campaign_Request.query.filter_by(s_user_id=id,name=name).first()
        ad_request=Ad_Request.query.filter_by(s_user_id=id,name=name).first()
        db.session.delete(campaign_obj)
        if campaign_request:
            db.session.delete(campaign_request)
        if ad_request:
            db.session.delete(ad_request)
        db.session.commit()

        campaign_info = fetch_campaigns(id)
        return render_template("campaigns.html", id=campaign_obj.s_user_id, campaigns=campaign_info, msg="Campaign added successfully.")
    
    return render_template("campaign.html", id=id)

@app.route("/s_find/<int:id>",methods=["GET","POST"])
def s_find(id):
    if request.method=="POST":
        name=request.form.get("name")
        category=request.form.get("category")
        if name and category:
            influencers=Influencer.query.filter_by(user_name=name,category=category).all()
        elif name:
            influencers=Influencer.query.filter_by(user_name=name).all()
        elif category:
            influencers=Influencer.query.filter_by(category=category).all()
        else:
            return render_template("s_find.html",id=id)
        
        influencer_ids = [influencer.id for influencer in influencers]
        camp_requests = Campaign_Request.query.filter(Campaign_Request.i_user_id.in_(influencer_ids)).all()
        status_dict = {req.i_user_id: req.status for req in camp_requests}
        campaign=Campaigns.query.filter_by(s_user_id=id).all()


        return render_template("s_find.html", id=id, influencers=influencers, status_dict=status_dict,campaign=campaign)
    return render_template("s_find.html",id=id)

@app.route("/camp_request/<int:id>/<int:influencer_id>",methods=["GET","POST"])
def campaign_request(id,influencer_id):
        campaign=request.form.get(f"category-{influencer_id}")
        payment=request.form.get(f"payment-{influencer_id}")
        message=request.form.get(f"message-{influencer_id}")

        camp=Campaigns.query.filter_by(name=campaign).first()
        if camp:
            existing_request = Campaign_Request.query.filter_by(
                s_user_id=id,
                i_user_id=influencer_id,
                campaign_id=camp.id
                ).first()

            if not existing_request:
                # Create a new request
                c_request_obj = Campaign_Request(
                name=campaign,
                payment=payment,
                    message=message,
                    s_user_id=id,
                    i_user_id=influencer_id,
                    campaign_id=camp.id,
                    status=1
                )
                db.session.add(c_request_obj)
                db.session.commit()
        name=request.form.get("name")
        category=request.form.get("category")
        if name and category:
            influencers=Influencer.query.filter_by(user_name=name,category=category).all()
        elif name:
            influencers=Influencer.query.filter_by(user_name=name).all()
        elif category:
            influencers=Influencer.query.filter_by(category=category).all()
        else:
            return render_template("s_find.html",id=id)
        
        influencer_ids = [influencer.id for influencer in influencers]
        camp_requests = Campaign_Request.query.filter(Campaign_Request.i_user_id.in_(influencer_ids)).all()
        status_dict = {req.i_user_id: req.status for req in camp_requests}
        campaign=Campaigns.query.filter_by(s_user_id=id).all()

        return render_template("s_find.html", id=id, influencers=influencers, status_dict=status_dict,campaign=campaign)
    # return render_template("s_find.html",id=id)

@app.route("/iprofile/<int:id>",methods=["GET","POST"])
def iprofile(id):
    usr=Influencer.query.filter_by(id=id).first()
    campaign=Campaigns.query.filter_by(i_user_id=id).all()
    # campaign_requests=Campaign_Request.query.filter_by(i_user_id=id).all()
    # ad_requests=Ad_Request.query.filter_by(i_user_id=id).all()
    
    return render_template("influencer_dashboard.html",id=usr.id,name=usr.user_name,
                           influencer_id=usr.id,campaigns=campaign)

@app.route("/irequest/<int:id>",methods=["GET","POST"])
def irequest(id):
    usr=Influencer.query.filter_by(id=id).first()
    campaign_requests=Campaign_Request.query.filter_by(i_user_id=id).all()
    
    return render_template("i_request.html",id=usr.id,name=usr.user_name,
                           influencer_id=usr.id,influencer=usr,campaign_request=campaign_requests)

@app.route("/i_find/<int:id>",methods=["GET","POST"])
def i_find(id):
    if request.method=="POST":
        name=request.form.get("name")
        if name:
            # Query the sponsor by the given username
            sponsor = Sponsor.query.filter_by(user_name=name).first()

            if sponsor:
                # Query campaigns associated with the sponsor's ID
                campaigns = Campaigns.query.filter_by(s_user_id=sponsor.id,visibility="public").all()

                campaign_ids = [campaign.id for campaign in campaigns]
                ad_requests = Ad_Request.query.filter(
                Ad_Request.i_user_id == id,
                Ad_Request.campaign_id.in_(campaign_ids)
                ).all()

                if ad_requests:
                    status_dict = {req.campaign_id: req.status for req in ad_requests}

                    return render_template("i_find.html", id=id, campaigns=campaigns,status_dict=status_dict)
                else:
                    return render_template("i_find.html", id=id, campaigns=campaigns)
    
    return render_template("i_find.html", id=id)

@app.route("/ad_request/<int:id>/<int:campaign_id>",methods=["GET","POST"])
def ad_request(id,campaign_id):
    message=request.form.get(f"message-{campaign_id}")
    campaign = Campaigns.query.get(campaign_id)
    
    # # Check if the campaign exists and belongs to a sponsor
    # if not campaign or not campaign.s_user_id:
    #     return "Campaign or Sponsor not found", 404
    
    # Get the sponsor ID from the campaign
    sponsor_id = campaign.s_user_id
    
    # Check if a similar ad request already exists to avoid duplicates
    # existing_request = Ad_Request.query.filter_by(
    #     i_user_id=id,
    #     campaign_id=campaign_id,
    #     s_user_id=sponsor_id
    # ).first()
    
    
    # if not existing_request:
    new_ad_request = Ad_Request(
    s_user_id=sponsor_id,
    i_user_id=id,
    campaign_id=campaign_id,
        name=campaign.name,
        message=message,
        status=1 
    )
    
    db.session.add(new_ad_request)
    db.session.commit()
    name=request.form.get("name")
    if name:
            # Query the sponsor by the given username
        sponsor = Sponsor.query.filter_by(user_name=name).first()

        if sponsor:
                # Query campaigns associated with the sponsor's ID
            campaigns = Campaigns.query.filter_by(s_user_id=sponsor.id,visibility="public").all()

            campaign_ids = [campaign.id for campaign in campaigns]
            ad_requests = Ad_Request.query.filter(
            Ad_Request.i_user_id == id,
            Ad_Request.campaign_id.in_(campaign_ids)
            ).all()

            if ad_requests:
                status_dict = {req.campaign_id: req.status for req in ad_requests}

                return render_template("i_find.html", id=id, campaigns=campaigns,status_dict=status_dict)
            
    return render_template("i_find.html", id=id, campaigns=None)

@app.route("/srequest/<int:id>",methods=["GET","POST"])
def srequest(id):
    usr=Sponsor.query.filter_by(id=id).first()
    ad_requests=Ad_Request.query.filter_by(s_user_id=id,status=1).all()
    
    return render_template("s_request.html",id=usr.id,name=usr.user_name,
                           sponsor_id=usr.id,sponsor=usr,ad_request=ad_requests)

@app.route("/s_request_action/<int:id>/<int:request_id>/<action>", methods=["POST"])
def s_request_action(id,request_id, action):
    # Fetch the request based on the request_id
    usr=Sponsor.query.filter_by(id=id).first()
    ad_request = Ad_Request.query.filter_by(id=request_id).first()
    # ad_request = Ad_Request.query.filter_by(id=request_id).first()
    
    if action == "accept":
        # Update the status to accepted (2)
        ad_request.status = 2
        campaign=Campaigns.query.filter_by(id=ad_request.campaign_id).first()
        campaign.i_user_id=ad_request.i_user_id
        campaign_request=Campaign_Request.query.filter_by(id=ad_request.campaign_id).first()
        if campaign_request:
            campaign_request.status=2
    elif action == "reject":
        # Update the status to rejected (3)
        ad_request.status = 3
        campaign_request=Campaign_Request.query.filter_by(id=ad_request.campaign_id).first()
        if campaign_request:
            campaign_request.status=3
    
    # Commit the changes to the database
    db.session.commit()
    ad_requests = Ad_Request.query.filter_by(i_user_id=id).all()
    return render_template("s_request.html",id=usr.id,name=usr.user_name,
                           sponsor_id=usr.id,sponsor=usr,ad_request=ad_requests)

@app.route("/i_request_action/<int:id>/<int:request_id>/<action>", methods=["POST"])
def i_request_action(id,request_id, action):
    # Fetch the request based on the request_id
    usr=Influencer.query.filter_by(id=id).first()
    campaign_request = Campaign_Request.query.filter_by(id=request_id).first()
    # ad_request = Ad_Request.query.filter_by(id=request_id).first()
    
    if action == "accept":
        # Update the status to accepted (2)
        campaign_request.status = 2
        campaign=Campaigns.query.filter_by(id=campaign_request.campaign_id).first()
        campaign.i_user_id=campaign_request.i_user_id
        ad_request=Ad_Request.query.filter_by(id=campaign_request.campaign_id).first()
        if campaign_request:
            campaign_request.status=2
    elif action == "reject":
        # Update the status to rejected (3)
        campaign_request.status = 3
        ad_request=Campaign_Request.query.filter_by(id=campaign_request.campaign_id).first()
        if ad_request:
            ad_request.status=3
    
    # Commit the changes to the database
    db.session.commit()
    campaign_requests = Campaign_Request.query.filter_by(s_user_id=id).all()
    return render_template("i_request.html",id=usr.id,name=usr.user_name,
                           sponsor_id=usr.id,sponsor=usr,campaign_request=campaign_requests)

@app.route("/users",methods=["GET","POST"])
def users():
    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers)

@app.route("/s_flag/<int:id>",methods=["GET","POST"])
def s_flag(id):
    sponsor=Sponsor.query.filter_by(id=id).first()
    sponsor.flagged=1
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers,id=sponsor.id)

@app.route("/i_flag/<int:id>",methods=["GET","POST"])
def i_flag(id):
    influencer=Influencer.query.filter_by(id=id).first()
    influencer.flagged=1
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers)

@app.route("/s_unflag/<int:id>",methods=["GET","POST"])
def s_unflag(id):
    sponsor=Sponsor.query.filter_by(id=id).first()
    sponsor.flagged=0
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers,id=sponsor.id)

@app.route("/i_unflag/<int:id>",methods=["GET","POST"])
def i_unflag(id):
    influencer=Influencer.query.filter_by(id=id).first()
    influencer.flagged=0
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers)

@app.route("/s_delete/<int:id>",methods=["GET","POST"])
def s_delete(id):
    sponsor=Sponsor.query.filter_by(id=id).first()
    campaigns=Campaigns.query.filter_by(s_user_id=id).all()
    ad_request=Ad_Request.query.filter_by(s_user_id=id).all()
    campaign_request=Campaign_Request.query.filter_by(s_user_id=id).all()
    for campaign in campaigns:
        db.session.delete(campaign)
    for ad in ad_request:
        db.session.delete(ad)
    for campaign in campaign_request:
        db.session.delete(campaign)
    db.session.delete(sponsor)
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers,id=sponsor.id)

@app.route("/i_delete/<int:id>",methods=["GET","POST"])
def i_delete(id):
    influencer=Influencer.query.filter_by(id=id).first()
    campaigns=Campaigns.query.filter_by(i_user_id=id).all()
    ad_request=Ad_Request.query.filter_by(i_user_id=id).all()
    campaign_request=Campaign_Request.query.filter_by(i_user_id=id).all()
    for campaign in campaigns:
        db.session.delete(campaign)
    for ad in ad_request:
        db.session.delete(ad)
    for campaign in campaign_request:
        db.session.delete(campaign)
    db.session.delete(influencer)
    db.session.commit()

    sponsors=Sponsor.query.filter_by().all()
    influencers=Influencer.query.all()
    return render_template("admin_users.html",sponsors=sponsors,influencers=influencers)


@app.route("/logout", methods=["GET","POST"])
def logout():
    return render_template("login.html")

@app.route('/stats')
def stats():
    sponsors_count = Sponsor.query.count()
    influencers_count = Influencer.query.count()
    campaigns_count = Campaigns.query.count()
    if not sponsors_count and not influencers_count and not campaigns_count:
        return render_template("admin_dashboard.html",user=0,
                               sponsor=sponsors_count,influencer=influencers_count,campaign=campaigns_count)
    c_save_path=pie_chart()
    b_save_path=bar_chart()
    return render_template("admin_dashboard.html", chart_path=c_save_path,bar_chart_path=b_save_path,
                           sponsor=sponsors_count,influencer=influencers_count,campaign=campaigns_count)

def pie_chart():
    labels = ['Sponsors', 'Influencers']
    sponsors_count = Sponsor.query.count()
    influencers_count = Influencer.query.count()
    sizes = [sponsors_count, influencers_count]
    colors = ['#ff9999','#66b3ff']

    # Plot the pie chart
    plt.figure(figsize=(4, 4))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=100)
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    plt.title("Users Distribution",pad=20)
    plt.tight_layout()

    save_path = os.path.join('static', 'img', 'chart.png')
    plt.savefig(save_path)
    plt.close() 
    return save_path

def bar_chart():
    sponsors_count = Sponsor.query.count()
    influencers_count = Influencer.query.count()
    campaigns_count = Campaigns.query.count()

    # Data for the bar chart
    categories = ['Sponsors', 'Influencers', 'Campaigns']
    counts = [sponsors_count, influencers_count, campaigns_count]

    # Create the bar chart
    plt.figure(figsize=(5, 4))
    plt.bar(categories, counts, color=['#ff9999', '#66b3ff', '#99ff99'])
    plt.xlabel('Categories')
    plt.ylabel('Count')
    plt.title('Number of Sponsors, Influencers, and Campaigns')
    plt.grid(axis='y', linestyle='--', alpha=0.7)
    plt.tight_layout()

    # Save the chart to a specific directory
    save_path = os.path.join('static', 'img', 'bar_chart.png')
    plt.savefig(save_path, bbox_inches='tight')
    plt.close()  # Close the plot to free memory
    return save_path