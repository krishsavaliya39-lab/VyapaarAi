from django.db import models
from django.db import models
from django.utils import timezone


class Ticket(models.Model):
    STATUS = [("open", "Open"), ("progress", "In progress"), ("resolved", "Resolved")]
    PRIORITY = [("low", "Low"), ("medium", "Medium"), ("high", "High")]
    CATEGORY = [(c, c) for c in ["General", "Refund", "Billing", "Order", "Technical"]]

    name = models.CharField(max_length=80)
    email = models.EmailField()
    message = models.TextField(max_length=2000)
    category = models.CharField(max_length=20, choices=CATEGORY, default="General")
    priority = models.CharField(max_length=10, choices=PRIORITY, default="medium")
    status = models.CharField(max_length=10, choices=STATUS, default="open")
    sentiment = models.CharField(max_length=10, default="Neutral")
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if self.status == "resolved":
            self.resolved_at = self.resolved_at or timezone.now()
        else:
            self.resolved_at = None
        super().save(*args, **kwargs)

# Create your models here.


class Reply(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="replies")
    sender = models.EmailField(default="vyapaar.ai@gmail.com")
    recipient = models.EmailField()
    text = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)


class Activity(models.Model):
    user = models.ForeignKey("auth.User", on_delete=models.PROTECT)
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE)
    action = models.CharField(max_length=20)
    detail = models.TextField()
    at = models.DateTimeField(auto_now_add=True)


class StaffProfile(models.Model):
    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)
    phone = models.CharField(max_length=10)


class Feedback(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE)
    staff = models.ForeignKey("auth.User", null=True, on_delete=models.SET_NULL)
    happy = models.BooleanField()
    at = models.DateTimeField(auto_now_add=True)


import re
from django.db.models.signals import post_save
from django.dispatch import receiver

BAD_WORDS = ["idiot", "stupid", "bastard", "shit", "fuck", "scam", "fraud", "cheater", "chor", "bakwas"]
BAD_PATTERN = re.compile(r"\b(" + "|".join(BAD_WORDS) + r")\w*", re.I)


class Flag(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="flag")
    reason = models.CharField(max_length=100)
    state = models.CharField(max_length=10, default="pending")


Ticket.safe_message = property(lambda self: BAD_PATTERN.sub("****", self.message))


@receiver(post_save, sender=Ticket)
def auto_flag(sender, instance, created, **kwargs):
    if created and BAD_PATTERN.search(instance.message):
        Flag.objects.create(ticket=instance, reason="Bad words")


class TicketDetail(models.Model):
    ticket = models.OneToOneField(Ticket, on_delete=models.CASCADE, related_name="detail")
    phone = models.CharField(max_length=10)
    product = models.CharField(max_length=100)
    order_number = models.CharField(max_length=40, blank=True)
    purchase_date = models.DateField(null=True, blank=True)
    wants = models.CharField(max_length=20)
