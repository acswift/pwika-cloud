"""Tests for the contact form: who a site's mail can go to."""

from unittest.mock import mock_open, patch

from django.core import mail
from django.test import TestCase

from svija.models import Control, Robots, Section, Settings


class MailViewTests(TestCase):
    """Mail goes to the addresses in the section's settings, and nowhere else."""

    def setUp(self):
        Control.objects.all().delete()
        Control.objects.create(mail_srv="mail.example.com")
        Settings.objects.all().delete()
        Robots.objects.create(name="test")
        self.section = Section.objects.create(
            code="xx",
            name="Test",
            default_page="home",
            email="owner@example.com",
            bcc="copy@example.com",
            subject="Contact form",
        )
        Settings.objects.create(section=self.section, url="example.com")

    def send(self, message, **headers):
        return self.client.post("/mail", {"message": message}, **headers)

    def test_goes_to_the_section_addresses(self):
        response = self.send("Hello", HTTP_REFERER="https://example.com/xx/contact")

        self.assertEqual(response.content, b"")
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertEqual(mail.outbox[0].bcc, ["copy@example.com"])
        self.assertEqual(mail.outbox[0].subject, "Contact form")

    def test_message_cannot_choose_recipients(self):
        message = (
            "Hello\nto:a@evil.example\ncc:b@evil.example\n"
            "bcc:c@evil.example\nsubject:Spam\nfrom:Your bank"
        )
        for site in ("pwika.com", "acswift.com"):
            with self.subTest(site=site):
                mail.outbox.clear()
                self.send(message, HTTP_REFERER=f"https://{site}/xx/contact")

                sent = mail.outbox[0]
                self.assertEqual(
                    sent.recipients(), ["owner@example.com", "copy@example.com"]
                )
                self.assertEqual(sent.subject, "Contact form")
                self.assertNotIn("Your bank", sent.from_email)

    def test_sender_is_the_server_itself(self):
        with patch("builtins.open", mock_open(read_data="mail.example.com\n")):
            self.send("Hello")
        self.assertEqual(
            mail.outbox[0].from_email, '"mail.example.com" <noreply@mail.example.com>'
        )

    def test_works_without_a_referer(self):
        self.assertEqual(self.send("Hello").content, b"")
        self.assertEqual(len(mail.outbox), 1)

    def test_empty_message_is_refused(self):
        self.assertEqual(self.send("").content, b"E1")
        self.assertEqual(len(mail.outbox), 0)

    def test_get_is_not_found(self):
        self.assertEqual(self.client.get("/mail").status_code, 404)
