# README.md from a template, so the numbers in every image's alt text stay current.
# Every image is a <picture> with a dark <source>. One with a phone variant is two of them, wide and
# phone, and the one for the other width shows an empty 0 by 0 image.
# Never put a width in the same media as prefers-color-scheme (#5648): for a visitor with a fixed theme
# GitHub's themed-picture script replaces that whole media with "always" or "not all", so the width is
# lost and a wide screen gets the phone picture. It leaves a media without a colour alone. GitHub also
# strips `sizes` and extra srcset candidates, so one <picture> cannot carry both choices.
from datetime import date
from html import escape

from board import board_label
from cards import app_fact, app_label, fmt, hero_label, whoami_label
from graphs import graph_titles, last_days, title_of, total_of


PHONE = ("hero", "github", "whoami")      # every picture that has a phone variant is called with phone=True


def line_title(data, today):
    return title_of(total_of(last_days(data, today)), "in the last 30 days")


ON_PHONE = "(max-width: 600px)"
ON_WIDE = "not all and (max-width: 600px)"      # not (min-width: 601px), because a zoomed 600.5 px would show both
BLANK = "assets/blank.svg"
BLANK_SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1" viewBox="0 0 1000 1"></svg>\n'


def one_picture(name, width, alt, hide_on=None):
    a = f"assets/{name}"
    hide = f'<source media="{hide_on}" srcset="{BLANK}" width="0" height="0">' if hide_on else ""
    attr = f'height="{width[1:]}"' if width.startswith("h") else f'width="{width}"'
    return (f'<picture>{hide}<source media="(prefers-color-scheme: dark)" srcset="{a}-dark.svg">'
            f'<img src="{a}-light.svg" {attr} alt="{escape(alt, quote=True)}"></picture>')


def picture(name, width, alt, phone=False):
    if not phone:
        return one_picture(name, width, alt)
    # no space between the two: it would take room in the rows of app cards and video tiles
    return one_picture(name, width, alt, ON_PHONE) + one_picture(f"{name}-phone", width, "", ON_WIDE)


def link(url, inner):
    return f'<a href="{url}">{inner}</a>'


def render(data, P):
    L = P["links"]
    out = [link(L["site"]["url"], picture("hero", "100%", hero_label(P, data), "hero" in PHONE)), ""]
    badges = []
    for key, name in (("youtube", "yt"), ("x", "x"), ("linkedin", "li"), ("site", "site")):
        alt = f"{L[key]['label']} {L[key]['handle']}".strip()
        badges.append(link(L[key]["url"], picture(f"badge-{name}", "h44", alt)))
    out += ['<p align="center">', *badges, "</p>", ""]
    out += [picture("github", "100%", board_label(data), "github" in PHONE), ""]
    for key, summary, total, title in graph_titles(data, date.fromisoformat(data["today"])):
        pic = picture(f"graph-{key}", "100%", title, True)
        if summary is None:
            out += [pic, ""]
        else:
            unit = "contribution" if total == 1 else "contributions"
            out += [f"<details><summary>{summary}: {fmt(total)} {unit}</summary>", "", pic, "", "</details>", ""]
    out += [picture("line-30d", "100%", line_title(data, date.fromisoformat(data["today"])), True), ""]
    out += [picture("whoami", "100%", whoami_label(data, P), "whoami" in PHONE), ""]
    out += [picture("label-ship", "100%", "What I ship", True), ""]
    apps = []
    for a in P["apps"]:
        alt = app_label(a, app_fact(a, data, P))
        apps.append(link(a["url"], picture(f"app-{a['id']}", "49%", alt, True)))
    out += ['<p align="center">', *apps, "</p>", ""]
    S = P["store_links"]
    more = " · ".join(link(m["url"], m["name"]) for m in P["more"])
    out += [f'<p align="center"><sub>Martva on {link(S["martva_google_play"], "Google Play")} and the '
            f'{link(S["martva_app_store"], "App Store")} · more ships: {more}</sub></p>', ""]
    out += [picture("label-videos", "100%", "Latest videos", True), ""]
    vids = [link(f"https://www.youtube.com/watch?v={v['id']}", picture(f"video-{v['id']}", "32%", v["title"], True))
            for v in data["videos"]["videos"]]
    out += ['<p align="center">', *vids, "</p>", ""]
    out += [f'<p align="center"><sub>Drawn in the ZazaG Dev design system · numbers and videos redrawn every night by a GitHub Action · '
            f'{link(L["site"]["url"], "zazag.dev")}</sub></p>', ""]
    return "\n".join(out)
