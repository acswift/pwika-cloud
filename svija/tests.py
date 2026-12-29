"""Tests for the contact form, the page cache, the images in Links folders and the pages."""

import os
import tempfile
from pathlib import Path
from unittest.mock import mock_open, patch

from django.contrib.auth.models import AnonymousUser
from django.core import mail
from django.core.cache import cache
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.http import HttpResponse
from django.test import RequestFactory, TestCase, TransactionTestCase
from django.urls import Resolver404, resolve

from svija.models import Robots, Section, Settings
from svija.views.Error404 import Error404
from svija.views.LinksView import LinksView
from svija.views.modules.cache_per_user import cache_per_user


class MailViewTests(TestCase):
    """Mail goes to the addresses in the section's settings, and nowhere else."""

    def setUp(self):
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


class PageCacheTests(TestCase):
    """The "cache active" box in URL & Settings turns the page cache on."""

    def setUp(self):
        cache.clear()
        self.addCleanup(cache.clear)
        Settings.objects.all().delete()

    def create_settings(self, **values):
        Robots.objects.create(name="test")
        section = Section.objects.create(code="xx", name="Test", default_page="home")
        return Settings.objects.create(section=section, url="example.com", **values)

    def count_renders(self):
        """Ask for the same page twice and return how often it was built."""
        renders = []

        @cache_per_user(ttl=60)
        def view(request):
            renders.append(request)
            return HttpResponse("page")

        for _ in range(2):
            request = RequestFactory().get("/xx/home")
            request.user = AnonymousUser()
            request.screen_code = "cp"
            view(request)
        return len(renders)

    def test_cache_on(self):
        self.create_settings(cached=True)
        self.assertEqual(self.count_renders(), 1)

    def test_cache_is_off_by_default(self):
        self.create_settings()
        self.assertEqual(self.count_renders(), 2)

    def test_no_settings_means_no_cache(self):
        self.assertEqual(self.count_renders(), 2)


class CacheMigrationTests(TransactionTestCase):
    """Migration 0332 carries the cache setting over to URL & Settings."""

    def migrate(self, name):
        executor = MigrationExecutor(connection)
        executor.migrate([("svija", name)])
        return executor.loader.project_state([("svija", name)]).apps

    def test_keeps_the_value_in_use(self):
        old = self.migrate("0331_alter_control_mail_srv")
        self.addCleanup(self.migrate, "0332_settings_cached")
        robots = old.get_model("svija", "Robots").objects.create(name="test")
        section = old.get_model("svija", "Section").objects.create(code="xx")
        old.get_model("svija", "Settings").objects.create(
            robots=robots, section=section, url="example.com"
        )
        control = old.get_model("svija", "Control")
        control.objects.all().delete()
        control.objects.create(cached=False, cached_h=True)

        new = self.migrate("0332_settings_cached")

        self.assertTrue(new.get_model("svija", "Settings").objects.get().cached)


class LinksViewTests(TestCase):
    """Images come from the site's SYNC folder, and nowhere else."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())

        # as on a server: SYNC is a link to a folder outside the project
        root = Path(folder.name)
        self.add(root / "home/SYNC/Pwika/Links/photo.jpg", b"photo")
        self.add(root / "home/secret.jpg", b"secret")
        self.add(root / "site/secret.jpg", b"secret")
        self.add(root / "site/SYNC-old/secret.jpg", b"secret")
        self.add(root / "site/static/svija/img/ff0000.jpg", b"missing")
        (root / "site/SYNC").symlink_to(root / "home/SYNC")
        os.chdir(root / "site")

    def add(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def get(self, path):
        response = self.client.get(path)
        return response.status_code, response.getvalue()

    def test_serves_an_image(self):
        self.assertEqual(self.get("/Pwika/Links/photo.jpg"), (200, b"photo"))

    def test_missing_image(self):
        self.assertEqual(self.get("/Pwika/Links/none.jpg"), (404, b"missing"))

    def test_cannot_leave_the_sync_folder(self):
        for path in (
            "/Pwika/Links/../../../secret.jpg",
            "/Pwika/Links/%2e%2e/%2e%2e/%2e%2e/secret.jpg",
            "/Pwika/Links/%252e%252e/%252e%252e/%252e%252e/secret.jpg",
            "/Pwika/Links/../../../SYNC-old/secret.jpg",
            "/../Links/../secret.jpg",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.get(path), (404, b"missing"))


class ImageExtensionCaseTests(TestCase):
    """Image URLs and 404 image fallbacks match extensions case-insensitively."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())

        root = Path(folder.name)
        self.add(root / "SYNC/Pwika/Links/photo.JPG", b"photo-upper")
        self.add(root / "static/svija/img/ff0000.jpg", b"missing-jpg")
        self.add(root / "static/svija/img/ff0000.png", b"missing-png")
        os.chdir(root)

    def add(self, path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def test_urls_match_uppercase_and_mixed_case_extensions(self):
        for path in (
            "/Pwika/Links/photo.JPG",
            "/Pwika/Links/photo.JPEG",
            "/Pwika/Links/photo.PNG",
            "/Pwika/Links/photo.GiF",
        ):
            with self.subTest(path=path):
                match = resolve(path)
                self.assertIs(match.func, LinksView)

        with self.assertRaises(Resolver404):
            resolve("/Pwika/Links/document.PDF")

    def test_links_view_serves_existing_and_missing_uppercase_images(self):
        found = self.client.get("/Pwika/Links/photo.JPG")
        self.assertEqual((found.status_code, found.getvalue()), (200, b"photo-upper"))

        missing = self.client.get("/Pwika/Links/none.JPG")
        self.assertEqual((missing.status_code, missing.getvalue()), (404, b"missing-jpg"))

    def test_error404_handles_uppercase_and_mixed_case_image_extensions(self):
        for path, expected in (
            ("/images/missing.JPG", b"missing-jpg"),
            ("/images/missing.PnG", b"missing-png"),
        ):
            with self.subTest(path=path):
                request = RequestFactory().get(path)
                response = Error404(request)
                self.assertEqual((response.status_code, response.getvalue()), (404, expected))

        non_image = Error404(RequestFactory().get("/images/missing.PDF"))
        self.assertEqual(non_image.status_code, 404)
        self.assertNotIn(non_image.getvalue(), (b"missing-jpg", b"missing-png"))


class PageViewTests(TestCase):
    """Pages build from a small copy of the demo site's database."""

    fixtures = ["test_site.json"]

    def test_page_without_user_agent(self):
        """Scripts and bots often send no User-Agent: the page still loads."""
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_page_with_user_agent(self):
        response = self.client.get(
            "/", HTTP_USER_AGENT="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
        )
        self.assertEqual(response.status_code, 200)
