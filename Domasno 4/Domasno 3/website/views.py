from flask import Blueprint, render_template
# from models import get_all_coin_names  # ← zemame site iminja na coins
from website.models import get_all_coin_names


views = Blueprint('views', __name__)

@views.route('/')
def home():
    coin_list = get_all_coin_names()  # zemanje na lista od baza
    return render_template("home.html", coin_list=coin_list)

