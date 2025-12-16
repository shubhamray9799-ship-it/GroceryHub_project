from django.db import models
from django.contrib.auth.models import User
from django.contrib.auth.hashers import make_password


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE) #this line connects auth_user and accounts_userprofile in sqlite
    phone = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=100)
    email = models.EmailField()

    def __str__(self):
        return self.name
    

class AdminProfile(models.Model):
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, unique=True)
    shopname = models.CharField(max_length=100)
    shop_address = models.TextField()
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=255)

    def save(self, *args, **kwargs):
        if not self.pk:  # only hash password on creation
            self.password = make_password(self.password)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name
