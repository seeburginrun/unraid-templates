# Unraid templates

Unraid Docker templates for Community Applications.

| Template | App |
|---|---|
| [stevefax.xml](stevefax.xml) | [stevefax](https://github.com/seeburginrun/stevefax): teletext-style pages from your RSS feeds |
| [marklaniscan.xml](marklaniscan.xml) | [markLaniscan](https://github.com/seeburginrun/markLaniscan): a live map and list of the devices on your network |
| [dungeons-on-rails.xml](dungeons-on-rails.xml) | [Dungeons on Rails](https://github.com/seeburginrun/dungeons-on-rails) (beta): a first fantasy roleplaying game for families, on a computer, tablets and phones |

Report problems with an app in its own repository.

## Pick a version

When you install an app, Community Applications asks which version you want:

- **Default** follows `latest`, so Unraid offers you each new release.
- A **version number** stays on that release. To move to a newer one, edit the container and change the
  tag in **Repository**.

## Change a template

Each app keeps its own copy of its template in its `deploy` folder. Change that copy first, then copy
it here.

GitHub checks each change, and checks again once a week:

- the XML is valid and has the fields Community Applications needs
- the template says the same as the app's own copy
- the icon and screenshots load, and each version it offers has an image

To run the check yourself: `python check.py`. It needs Python 3.9 or later and nothing else.

## Roadmap

Nothing is waiting. Each app has its own roadmap: [stevefax](https://github.com/seeburginrun/stevefax#roadmap),
[markLaniscan](https://github.com/seeburginrun/markLaniscan#roadmap) and
[Dungeons on Rails](https://github.com/seeburginrun/dungeons-on-rails/blob/main/ROADMAP.md).
