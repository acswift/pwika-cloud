# Development

Notes for working on Pwika Cloud itself. To run the tests, see the [README](../README.md#running-the-tests).

## Working on a Server

`pip install -e FOLDER` installs a clone so that Python uses its files directly. After a change, restart the sites:

```bash
touch /etc/uwsgi/sites/*.ini
```

On a test server, the sites can also restart by themselves when a Python file changes: add `py-autoreload = 1` to `/etc/uwsgi/sites/SITE.ini`. Leave it out on a real server, where it checks every file once a second.

If a change adds a migration or touches `static/`, each site also needs:

```bash
source /opt/venv/djangoEnv/bin/activate
cd /srv/pwika/SITE
python manage.py migrate
python manage.py collectstatic --noinput
```

## Translations

The admin is in English and French. Text to translate is written `_('text')` in Python and `{% trans "text" %}` in templates. After adding some:

```bash
cd svija
django-admin makemessages --all
vi -O locale/*/LC_MESSAGES/django.po
django-admin compilemessages
```

Commit the `.mo` files too: servers use them as they are. Words that Django needs but the code doesn't contain are listed at the top of `admin.py`.

## The Admin's Appearance

`static/admin/css/admin-extra.css` is loaded after Django's own CSS and follows the same order as Django's `base.css`. When a rule doesn't win over Django's, put `body` in front of it.

`static/admin/js/ifempty.js` opens the parts of a form that contain something. Django can only open or close all of them, which hid scripts and modules that were in use.

## News in the Admin

The admin shows a message loaded from `msg.pwika.com/cloud/VERSION/en.html` (and `fr.html`), so each version can have its own. The file holds only HTML and its CSS, without `<head>` or `<body>`.

## Updating GSAP

`static/svija/js/gsap.min.js` is the official file, unchanged. To update it, choose a version from [npm](https://www.npmjs.com/package/gsap?activeTab=versions):

```bash
curl -fo svija/static/svija/js/gsap.min.js https://cdn.jsdelivr.net/npm/gsap@3.15.1/dist/gsap.min.js
```

Then check a few animated pages, and run `collectstatic` on each site.

## Releasing

1. on a branch, change the version in `setup.py`, `views/__init__.py`, `static/admin/js/fetch-remote.js` and `templates/admin/base_site.html`
2. merge it, then tag `main`: `git tag -a v2.4.1 -m "Pwika Cloud 2.4.1"`
3. push the tag and make a release with `gh release create`
