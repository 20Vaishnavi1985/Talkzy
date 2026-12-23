from django.db import models

# Create your models here.
from django.db import models
from django.utils import timezone


class EmailOTP(models.Model):
    full_name = models.CharField(max_length=100)
    username = models.CharField(max_length=150)
    email = models.EmailField()
    password_hash = models.CharField(max_length=128)
    otp = models.CharField(max_length=128)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return (timezone.now() - self.created_at).total_seconds() > 300

    def __str__(self):
        return self.email