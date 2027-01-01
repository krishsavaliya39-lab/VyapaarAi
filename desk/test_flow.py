import tempfile
from pathlib import Path
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth.models import User
from django.test import TestCase

from .models import Ticket


class FlowTests(TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        patcher = patch("desk.photo.FOLDER", Path(folder.name))
        patcher.start()
        self.addCleanup(patcher.stop)
        User.objects.create_user("VA900", password="Test-pass-123", is_staff=True)

    def send_complaint(self):
        data = {}
        for key, field in self.client.get("/").context["form"].fields.items():
            choices = [v for v, _ in getattr(field, "choices", []) if v]
            if choices: data[key] = choices[0]
            elif "email" in key: data[key] = "test@example.com"
            elif "mobile" in key or "phone" in key: data[key] = "9000000000"
            elif "date" in key or "bought" in key: data[key] = "2026-12-29"
            else: data[key] = "The box is damaged, I want a refund"
        self.client.post("/", data)
        return Ticket.objects.filter(email="test@example.com").first()

    def staff_login(self):
        self.client.post("/login/", {"username": "VA900", "password": "Test-pass-123"})

    def test_complaint_is_saved_with_high_priority(self):
        ticket = self.send_complaint()
        self.assertIsNotNone(ticket)
        self.assertEqual(ticket.priority, "high")

    def test_visitor_cannot_open_private_pages(self):
        for url in ["/dashboard/", "/panel/", "/panel/delete/", "/box-check/"]:
            self.assertNotEqual(self.client.get(url).status_code, 200, url)

    def test_staff_can_open_dashboard_and_ticket(self):
        ticket = self.send_complaint()
        self.staff_login()
        self.assertEqual(self.client.get("/dashboard/").status_code, 200)
        self.assertEqual(self.client.get(f"/ticket/{ticket.pk}/").status_code, 200)

    def test_staff_cannot_open_admin_or_delete(self):
        ticket = self.send_complaint()
        self.staff_login()
        self.assertNotEqual(self.client.get("/panel/").status_code, 200)
        self.client.post("/panel/delete/", {"pk": ticket.pk})
        self.assertTrue(Ticket.objects.filter(pk=ticket.pk).exists())

    def test_wrong_admin_code_keeps_admin_login_closed(self):
        wrong = "0000" if settings.ADMIN_CODE != "0000" else "1111"
        self.client.post("/admin-code/", {"code": wrong})
        self.assertNotEqual(self.client.get("/admin-login/").status_code, 200)
