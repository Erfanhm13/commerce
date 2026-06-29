from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    pass


class Category(models.Model):
    category = models.CharField(max_length=64, blank=True, null=True)

    def __str__(self):
        return f'{self.category}'


class Bid(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_bid')
    current_bid = models.DecimalField(decimal_places=2, max_digits=10, null=True)

    def __str__(self):
        return f'{self.user} bid is : {self.current_bid}'


class Listing(models.Model):
    title = models.CharField(max_length=64)
    description = models.TextField(null=True, blank=True)
    firstBid = models.DecimalField(decimal_places=2, max_digits=10, null=True)
    lastBid = models.ForeignKey(Bid, on_delete=models.PROTECT, blank=True, null=True, related_name='last_bid')
    image = models.CharField(max_length=20000, blank=True)
    isActive = models.BooleanField(default=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True,
                                 related_name='category_item')
    watchList = models.ManyToManyField(User, blank=True, null=True, related_name='user_watchlist')
    winner = models.ForeignKey(User,on_delete=models.CASCADE, blank=True, null=True, related_name='user_winnings')

    def __str__(self):
        return f'{self.title}'


class Comment(models.Model):
    comment = models.TextField(null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, related_name='user_comment')
    item = models.ForeignKey(Listing, on_delete=models.CASCADE, null=True, related_name='item_comment')
    date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user} commented on {self.item}"
