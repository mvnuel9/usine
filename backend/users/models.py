import re
import uuid
from django.db import models
from django.utils import timezone
from django.db.models.signals import pre_save
from django.dispatch import receiver
from django.contrib.auth.models import PermissionsMixin , AbstractUser

# Create your models here.

class User(AbstractUser, PermissionsMixin):

    ROLES =[
        ('admin', 'Responsable'),
        {'customer', 'Utilisateur'},
        {'operator', 'Operateur'},
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)
    role = models.CharField(max_length=20, choices=ROLES, default='customer')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.email