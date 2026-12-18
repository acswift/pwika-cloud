# Pwika Cloud

[![lint and test](https://github.com/acswift/pwika-cloud/actions/workflows/lint.yml/badge.svg?branch=main)](https://github.com/acswift/pwika-cloud/actions/workflows/lint.yml)

![Pwika Cloud's admin: settings, pages, modules, fonts, scripts and redirects](images/pwika-cloud.png)

Pwika Cloud is the server side of [Pwika](https://github.com/acswift/pwika), a way to build websites in Adobe Illustrator. It's a Django application that turns a folder of SVG files into a real website, with addresses, languages, selectable text, animation and a contact form.

## How It Works

1. The designer saves a page in Illustrator, and the [Pwika panel](https://github.com/acswift/pwika-panel) exports it as SVG.
2. [Pwika Sync](https://github.com/acswift/pwika-sync) copies the files to the server.
3. When someone visits the page, Pwika Cloud puts it together: it picks the version for the visitor's language and screen, adapts the SVG for the web, and adds the fonts, modules and scripts.

## Features

- **pages** in several languages, with a separate layout for each screen size
- **modules** shared between pages, such as a menu or a footer
- **fonts** from Google, Adobe or the site's own files, matched to the ones used in Illustrator
- **scripts** for a single page or the whole site, and animation with [GSAP](https://gsap.com)
- **search engines**: page titles, text versions of pages, a sitemap, `robots.txt` and redirects
- **contact form** that can only write to the site's owner
- **page cache** that can be turned on for each site
- **admin** in English and French

## Documentation

- [the Pwika wiki](https://github.com/acswift/pwika/wiki): using Pwika, from installing it to fonts, animation and settings
- [How Pages Work](docs/how-pages-work.md): what happens between a request and the finished page
- [Development](docs/development.md): translations, the admin, updating a server, releasing

## Installing

Pwika Cloud runs on a Debian server with PostgreSQL, nginx and uWSGI. Two other repos do the work:

1. [pwika-server](https://github.com/acswift/pwika-server) sets up the server and installs Pwika Cloud
2. [pwika-admin](https://github.com/acswift/pwika-admin) creates the sites

What changed in each version is in the [releases](https://github.com/acswift/pwika-cloud/releases).

## Running the Tests

The tests use an in-memory SQLite database, so they need no server:

```bash
python3 -m venv venv
source venv/bin/activate
pip install django django-ckeditor django-model-utils requests
python -m django test --settings=test_settings
```

## What's Inside

```text
svija/                    the Django application (Svija is Pwika's old name)
├── models.py             sites, sections, pages, modules, fonts, scripts…
├── admin.py              the admin
├── views/                one file per kind of request
│   └── modules/          the steps that build a page
├── templates/            the page's HTML, CSS and JavaScript
├── static/               files for the admin and the sites
├── locale/               English and French translations
├── migrations/
└── tests.py
test_settings.py          settings for the tests
docs/                     how it works, for developers
```

## Questions and Bugs

Found a bug? Please [open an issue](https://github.com/acswift/pwika-cloud/issues). For a security problem, see [SECURITY.md](SECURITY.md).

## License

Copyright (c) Andrew Swift — [GNU AGPL v3](LICENSE) or later, except [GSAP](https://gsap.com), which is included under [its own licence](https://gsap.com/standard-license).

## Author

Made by [Andrew Swift](https://github.com/acswift), a full-stack developer in Toulouse — [LinkedIn](https://www.linkedin.com/in/andrew-swift-89415014b/)
