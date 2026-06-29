from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login", views.login_view, name="login"),
    path("logout", views.logout_view, name="logout"),
    path("register", views.register, name="register"),
    path("add_item", views.add_listing, name="add_listing"),
    path("listing/<int:item_id>", views.listing_page, name="listing_page"),
    path("winnings", views.winning_page, name="winning_page"),
    path("watchlist", views.watchlist, name="watchlist"),
    path("category/<int:cat_id>", views.category, name="category")
]
