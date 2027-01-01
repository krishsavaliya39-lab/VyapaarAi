from django import forms
from .models import Ticket


class NewTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["name", "email", "message"]
        labels = {"name": "Your name", "message": "What went wrong?"}


class UpdateTicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ["category", "priority", "status"]