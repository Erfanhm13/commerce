from django.contrib.auth import authenticate, login, logout
from django.db import IntegrityError
from django.http import HttpResponseRedirect
from django.shortcuts import render, get_object_or_404
from django.urls import reverse

from .models import User, Listing, Bid, Category, Comment
from django import forms


class BidForm(forms.ModelForm):
    class Meta:
        model = Bid
        fields = ('current_bid',)
        widgets = {'current_bid': forms.NumberInput(attrs={'class': 'form-control col-sm-3 mx-3', 'min': '0'})}
        labels = {'currentBid': 'Place Your Bid '}


class CreateListingForm(forms.ModelForm):
    class Meta:
        model = Listing
        fields = ('title', 'description', 'image', 'firstBid', 'category')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control mb-4'}),
            'description': forms.Textarea(attrs={'class': 'form-control mb-4'}),
            'firstBid': forms.NumberInput(attrs={'class': 'form-control mb-4', 'min': '0'}),
            'image': forms.TextInput(attrs={'class': 'form-control mb-4'}),
            'category': forms.Select(attrs={'class': 'form-select mb-4 col-sm-3'})
        }
        labels = {'firstBid': 'Starting Bid'}


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('comment',)
        widgets = {'comment': forms.Textarea(attrs={'class': 'form-control col-sm-7 ml-2', 'rows': '2'})}
        labels = {'comment': 'Write Your Comment '}


def index(request):
    items = Listing.objects.all()
    user = request.user
    win_count = 0
    watchlist_count = 0
    categories = Category.objects.all()
    if user.is_authenticated:
        win_count = len(user.user_winnings.all())
        watchlist_count = len(user.user_watchlist.all())
    return render(request, "auctions/index.html", {
        "items": items, "win_count": win_count, "watchlist_count": watchlist_count,
        "categories": categories
    })


def login_view(request):
    categories = Category.objects.all()
    if request.method == "POST":

        # Attempt to sign user in
        username = request.POST["username"]
        password = request.POST["password"]
        user = authenticate(request, username=username, password=password)

        # Check if authentication successful
        if user is not None:
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
        else:
            return render(request, "auctions/login.html", {
                "message": "Invalid username and/or password.", "categories": categories
            })
    else:
        return render(request, "auctions/login.html", {
            "categories": categories
        })


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("index"))


def register(request):
    categories = Category.objects.all()
    if request.method == "POST":
        username = request.POST["username"]
        email = request.POST["email"]

        # Ensure password matches confirmation
        password = request.POST["password"]
        confirmation = request.POST["confirmation"]
        if password != confirmation:
            return render(request, "auctions/register.html", {
                "message": "Passwords must match.", "categories": categories
            })

        # Attempt to create new user
        try:
            user = User.objects.create_user(username, email, password)
            user.save()
        except IntegrityError:
            return render(request, "auctions/register.html", {
                "message": "Username already taken.", "categories": categories
            })
        login(request, user)
        return HttpResponseRedirect(reverse("index"))
    else:
        return render(request, "auctions/register.html", {
            "categories": categories
        })


def add_listing(request):
    add_form = CreateListingForm()
    user = request.user
    categories = Category.objects.all()
    win_count = len(user.user_winnings.all())
    watchlist_count = len(user.user_watchlist.all())
    if request.method == 'POST':
        add_form = CreateListingForm(request.POST)
        if add_form.is_valid():
            title = add_form.cleaned_data['title']
            description = add_form.cleaned_data['description']
            img_url = add_form.cleaned_data['image']
            first_bid = add_form.cleaned_data['firstBid']
            try:
                item_category = add_form['category'].value()
                item_category = Category.objects.get(pk=item_category)
            except ValueError:
                item_category = None
            new_listing = Listing(title=title, description=description,
                                  image=img_url, owner=user, category=item_category, firstBid=first_bid)
            new_listing.save()
            return HttpResponseRedirect(reverse("index"))
        else:
            render(request, "auctions/add_listing.html", {
                "add_form": add_form, "win_count": win_count, "watchlist_count": watchlist_count,
                "categories": categories
            })
    return render(request, "auctions/add_listing.html", {
        "add_form": add_form, "win_count": win_count, "watchlist_count": watchlist_count,
        "categories": categories
    })


def listing_page(request, item_id):
    item = get_object_or_404(Listing, pk=item_id)
    bid_form = BidForm()
    categories = Category.objects.all()
    comment_form = CommentForm()
    user = request.user
    bid_error = False
    comments = Comment.objects.all()
    if user.is_authenticated:
        win_count = len(user.user_winnings.all())
        watchlist = user.user_watchlist.all()
        watchlist_count = len(user.user_watchlist.all())
        item_in_watchlist = False
        for each_list in watchlist:
            if item == each_list:
                item_in_watchlist = True
        if request.method == 'POST':
            if 'current_bid' in request.POST:
                bid_form = BidForm(request.POST)
                if bid_form.is_valid():
                    last_bid = bid_form.cleaned_data['current_bid']
                    if item.lastBid is None:
                        if float(last_bid) > item.firstBid:
                            new_bid = Bid(user=user, current_bid=float(last_bid))
                            new_bid.save()
                            Listing.objects.filter(pk=item_id).update(lastBid=new_bid)
                            item = Listing.objects.get(pk=item_id)
                        else:
                            bid_error = True
                    else:
                        if float(last_bid) > item.lastBid.current_bid:
                            new_bid = Bid(user=user, current_bid=float(last_bid))
                            new_bid.save()
                            Listing.objects.filter(pk=item_id).update(lastBid=new_bid)
                            item = Listing.objects.get(pk=item_id)
                        else:
                            bid_error = True
            if 'add' in request.POST:
                item.watchList.add(user)
                item_in_watchlist = True
                watchlist_count = len(user.user_watchlist.all())
            if 'remove' in request.POST:
                item.watchList.remove(user)
                item_in_watchlist = False
                watchlist_count = len(user.user_watchlist.all())
            if 'close' in request.POST:
                Listing.objects.filter(pk=item_id).update(isActive=False)
                if item.lastBid is None:
                    winner = user
                else:
                    winner = item.lastBid.user
                Listing.objects.filter(pk=item_id).update(winner=winner)
                item.watchList.clear()
                win_count = len(user.user_winnings.all())
                return HttpResponseRedirect(reverse('index'))
            if 'comment' in request.POST:
                comment_form = CommentForm(request.POST)
                if comment_form.is_valid():
                    comment = comment_form.cleaned_data['comment']
                    new_comment = Comment(user=user, item=item, comment=comment)
                    new_comment.save()
                    return HttpResponseRedirect(reverse('listing_page', args=(item_id,)))
            return render(request, "auctions/listing_page.html", {
                "item": item, "user": user, "watchlist_user": item_in_watchlist, "id": item_id,
                "bid_form": BidForm(), "error": bid_error, "win_count": win_count, "comment_form": comment_form,
                "comments": comments, "watchlist_count": watchlist_count, "categories": categories
            })
        else:
            return render(request, "auctions/listing_page.html", {
                "item": item, "user": user, "watchlist_user": item_in_watchlist, "id": item_id,
                "bid_form": bid_form, "win_count": win_count, "comment_form": comment_form,
                "comments": comments, "watchlist_count": watchlist_count, "categories": categories
            })
    else:
        return render(request, "auctions/listing_page.html", {
            "item": item, "user": user, "id": item_id, "comment_form": comment_form,
            "comments": comments, "categories": categories
        })


def winning_page(request):
    user = request.user
    categories = Category.objects.all()
    winning_items = user.user_winnings.all()
    win_count = len(user.user_winnings.all())
    watchlist_count = len(user.user_watchlist.all())
    return render(request, "auctions/winning_auction.html", {
        "user": user, "items": winning_items, "win_count": win_count,
        "watchlist_count": watchlist_count, "categories": categories
    })


def watchlist(request):
    user = request.user
    categories = Category.objects.all()
    watchlist_items = user.user_watchlist.all()
    watchlist_count = len(user.user_watchlist.all())
    win_count = len(user.user_winnings.all())
    return render(request, "auctions/watchlist.html", {
        "user": user, "items": watchlist_items, "watchlist_count": watchlist_count,
        "win_count": win_count, "categories": categories
    })


def category(request, cat_id):
    user = request.user
    win_count = 0
    watchlist_count = 0
    categories = Category.objects.all()
    if user.is_authenticated:
        win_count = len(user.user_winnings.all())
        watchlist_count = len(user.user_watchlist.all())
    if cat_id == 0:
        other_cat = Listing.objects.filter(category__isnull=True)
        return render(request, "auctions/category.html", {
            "cat_name": "Other", "items": other_cat, "win_count": win_count,
            "watchlist_count": watchlist_count, "categories": categories
        })
    else:
        cat_name = get_object_or_404(Category, pk=cat_id)
        items = Listing.objects.filter(category=cat_id)
        return render(request, "auctions/category.html", {
            "items": items, "cat_name": cat_name, "categories": categories,
            "win_count": win_count, "watchlist_count": watchlist_count
        })
