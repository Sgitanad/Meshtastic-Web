from django.db import models
from django.utils.timezone import now

class LoRaMessage(models.Model):
    direction = models.CharField(max_length=2)  # RX or TX
    sender = models.CharField(max_length=50)
    channel = models.IntegerField()
    message = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.direction} - {self.sender}"

class ThermalData(models.Model):
    node_id = models.CharField(max_length=50)

    temperature = models.FloatField(null=True, blank=True)
    humidity = models.FloatField(null=True, blank=True)
    pressure = models.FloatField(null=True, blank=True)

    gas = models.FloatField(null=True, blank=True)
    iaq = models.FloatField(null=True, blank=True)
    dew_point = models.FloatField(null=True, blank=True)

    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.node_id} @ {self.timestamp}"


class Node(models.Model):
    node_id = models.CharField(max_length=50, unique=True)
    user = models.CharField(max_length=100, blank=True, null=True)
    hardware = models.CharField(max_length=50, blank=True, null=True)
    battery = models.CharField(max_length=20, blank=True, null=True)
    snr = models.FloatField(blank=True, null=True)
    channel_util = models.FloatField(blank=True, null=True)
    last_heard = models.DateTimeField(default=now)

    def __str__(self):
        return f"{self.user} ({self.node_id})"