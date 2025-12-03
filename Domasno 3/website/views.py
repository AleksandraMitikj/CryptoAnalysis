# from flask import Blueprint,render_template
#
# #cuva url za da najdemo ....
# views = Blueprint('views',__name__)
#
# @views.route('/')
# def home():
#     return render_template("home.html")
#
from flask import Blueprint, render_template
# from models import get_all_coin_names  # ← ова е важно
from website.models import get_all_coin_names


views = Blueprint('views', __name__)

@views.route('/')
def home():
    coin_list = get_all_coin_names()  # земаш листа од база
    return render_template("home.html", coin_list=coin_list)

