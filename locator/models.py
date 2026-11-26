from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class ATM(models.Model):
    """A bank ATM and its reported location and availability."""

    bank_name = models.CharField(max_length=100)
    location = models.CharField(max_length=255)
    latitude = models.FloatField(
        validators=[MinValueValidator(-90), MaxValueValidator(90)]
    )
    longitude = models.FloatField(
        validators=[MinValueValidator(-180), MaxValueValidator(180)]
    )
    is_functional = models.BooleanField(default=True)
    has_cash = models.BooleanField(default=True)
    added_on = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.bank_name} ATM at {self.location}"
