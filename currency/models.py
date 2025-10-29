from django.db import models
from django.utils import timezone
import random

class Country(models.Model):
    name = models.CharField(max_length=100, unique=True)
    capital = models.CharField(max_length=100, blank=True, null=True)
    region = models.CharField(max_length=100, blank=True, null=True)
    population = models.BigIntegerField()
    currency_code = models.CharField(max_length=10, blank=True, null=True)
    exchange_rate = models.FloatField(blank=True, null=True)
    estimated_gdp = models.FloatField(blank=True, null=True)
    flag_url = models.URLField(blank=True, null=True)
    last_refreshed_at = models.DateTimeField(default=timezone.now)

    def compute_gdp(self):
        if self.exchange_rate and self.exchange_rate != 0:
            multiplier = random.randint(1000, 2000)
            self.estimated_gdp = (self.population * multiplier) / self.exchange_rate
        else:
            self.estimated_gdp = 0
        return self.estimated_gdp

    def __str__(self):
        return self.name
