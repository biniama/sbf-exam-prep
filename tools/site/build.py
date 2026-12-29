#!/usr/bin/env python3
"""Builds the landing page: sbf-hosting/site/index.html (German) and en.html (English).

    python3 tools/site/build.py           writes the pages
    python3 tools/site/build.py --check   checks that the pages match this script and the catalogue

The sample questions come from shared/sbf_exam_questions.json, so the page shows the same text,
answers and explanations as the apps. Needs Python 3.9 and nothing else.
"""
import html
import json
import os
import random
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = os.path.join(ROOT, "sbf-hosting", "site")

# ---- The public store listings. While a value is empty its button reads "coming soon"
# and school codes for that store are explained instead of linked.
APP_STORE_ID = "6762590858"  # the number in https://apps.apple.com/app/id<number>
PLAY_PACKAGE = "ai.biniam.sbfexamprep"  # the applicationId, once the listing is public
BASE_URL = "https://sbf-exam-prep.fidel-quest.workers.dev"  # the site's own domain, without a slash at the end
HAS_IMPRESSUM = os.path.exists(os.path.join(SITE, "impressum.html"))

SAMPLES = ["shared_030", "binnen_200", "see_195", "shared_024", "see_104", "binnen_180", "see_284", "segeln_295"]

T = {
    "de": {
        "path": "/", "other_path": "/en", "other": "English", "other_lang": "en",
        "title": "Sportbootführerschein Theorie lernen: SBF Binnen & See App",
        "description": "Alle 513 amtlichen Fragen für den Sportbootführerschein Binnen (Motor und Segel) und See mit Erklärungen und Prüfungssimulation. Für iPhone, iPad und Android. Kostenlos testen, kein Abo.",
        "nav": [("#fragen", "Probefragen"), ("#pruefung", "Prüfung"), ("#preise", "Preise"), ("#code", "Schulcode")],
        "h1": "Bereit für die Theorieprüfung zum Sportbootführerschein",
        "lead": "Alle 513 amtlichen Fragen für Binnen und See, jede mit Erklärung. Du übst, was du noch nicht kannst, und gehst erst zur Prüfung, wenn die Simulation sitzt.",
        "free": "Kostenlos testen. Kein Abo, kein Konto, keine Werbung.",
        "ios": "Laden im App Store", "android": "Bei Google Play laden",
        "ios_soon": "Bald im App Store", "android_soon": "Bald bei Google Play",
        "try": "Probefragen beantworten",
        "shot_home": "Startbildschirm der App mit Trefferquote und fälligen Wiederholungen",
        "shot_question": "Frage zu Segelmanövern mit Zeichnung und englischer Übersetzung",
        "shot_exam": "Prüfungssimulation in der App",
        "quiz_h": "Schaffst du diese acht Fragen?",
        "quiz_p": "Sie stammen aus dem amtlichen Katalog, genau wie in der Prüfung. Tippe auf eine Antwort.",
        "parts": {"Shared": "Basisfrage", "Binnen": "SBF Binnen", "Segeln": "SBF Binnen, Segeln", "See": "SBF See"},
        "of": "Frage {n} von {total}", "right": "Richtig.", "wrong": "Nicht ganz. Richtig ist: ", "next": "Nächste Frage",
        "finish": "Ergebnis ansehen", "again": "Noch einmal", "score": "{right} von {total} richtig",
        "score_good": "Stark. Die übrigen 505 Fragen warten in der App.",
        "score_more": "Genau dafür ist die App da: Sie bringt dir die Fragen zurück, die noch nicht sitzen.",
        "image_alt": "Abbildung zur Frage",
        "noscript": "Zum Beantworten der Probefragen bitte JavaScript einschalten.",
        "how_h": "So lernst du mit der App",
        "how": [
            ("Verstehen statt auswendig lernen", "Zu jeder Frage steht kurz, warum die richtige Antwort richtig ist. Die Antworten sind gemischt, damit du dir nicht die Position merkst."),
            ("Wiederholen, was noch nicht sitzt", "Fragen kommen nach 1, 3, 7, 14 und 30 Tagen wieder. Eine falsche Antwort beginnt von vorn."),
            ("Zeichen sehen, Signale hören", "Lichter, Tonnen, Tafeln und Flaggen sind klar gezeichnet und lassen sich vergrößern. Schallsignale spielst du ab."),
            ("Kartenaufgaben üben", "Alle 15 amtlichen Navigationsaufgaben für den SBF See, Schritt für Schritt mit Rechnung erklärt."),
        ],
        "exam_h": "Die Prüfung, wie sie wirklich abläuft",
        "exam_p": "Die Simulation nutzt die amtliche Zusammensetzung. Rückmeldung gibt es erst am Ende.",
        "exam_head": ["Schein", "Fragen", "Bestanden mit", "Zeit"],
        "exam": [
            ("Binnen, Motor", "7 Basis + 23 Binnen", "5 von 7 und 18 von 23", "45 min"),
            ("Binnen, Segel", "4 Basis + 14 Binnen + 7 Segeln", "20 von 25", "35 min"),
            ("Binnen, Motor und Segel", "7 Basis + 23 Binnen + 7 Segeln", "5, 18 und 5", "60 min"),
            ("See", "7 Basis + 23 See, dazu die Navigationsaufgabe", "5 von 7 und 18 von 23", "60 min"),
        ],
        "devices_h": "Auf dem Gerät, das du dabei hast",
        "devices": [
            ("iPhone und iPad", "Mit Widget, geteilter Ansicht und Abgleich über iCloud, wenn du ihn einschaltest."),
            ("Android", "Für Smartphones, Foldables und Tablets. Dein Fortschritt ist in der Android-Sicherung enthalten."),
            ("Ohne Netz", "Die App funktioniert komplett offline, auch am Steg. Es gibt kein Tracking."),
            ("Deutsch und Englisch", "Die Fragen stehen auf Deutsch wie in der Prüfung, auf Wunsch mit englischer Übersetzung darunter."),
        ],
        "price_h": "Einmal zahlen, behalten",
        "price_p": "Gekauft wird in der App über den App Store oder Google Play. Preise für Deutschland; es gilt der Preis, den der Store anzeigt.",
        "prices": [
            ("Kostenlos", "0 €", ["Alle 72 Basisfragen", "Auswahl aus jedem Thema", "Navigationsaufgabe 1", "Eine Prüfungssimulation je Schein"]),
            ("SBF Binnen", "9,99 €", ["Alle 181 Binnenfragen", "Alle 47 Segelfragen", "Unbegrenzte Simulationen"]),
            ("SBF Binnen + See", "14,99 €", ["Alles aus Binnen und See", "Alle 15 Navigationsaufgaben", "Günstiger als einzeln"]),
            ("SBF See", "9,99 €", ["Alle 213 Seefragen", "Alle 15 Navigationsaufgaben", "Unbegrenzte Simulationen"]),
        ],
        "code_h": "Code von deiner Bootsschule?",
        "code_p": "Er schaltet die App frei, ohne dass du zahlst. Du brauchst den Code für das System, auf dem du lernst.",
        "code_label": "Schulcode eingeben und im Store einlösen", "code_ios": "Im App Store einlösen", "code_android": "Bei Google Play einlösen",
        "code_empty": "Bitte gib zuerst deinen Code ein.",
        "code_app": "In der App geht es auch: Einstellungen, dann „Schulcode einlösen“.",
        "code_soon": "Installiere die App und öffne Einstellungen, dann „Schulcode einlösen“.",
        "school_h": "Du leitest eine Bootsschule?",
        "school_p": "Gib deinen Schülern die App mit: Du bekommst Codes, die Binnen, See oder beides freischalten. Schreib uns, wie viele du brauchst.",
        "school_link": "Kontakt aufnehmen", "help": "/hilfe",
        "source": "Die Fragen stammen aus dem amtlichen Fragenkatalog der Generaldirektion Wasserstraßen und Schifffahrt (Stand August 2023), veröffentlicht auf {elwis}. SBF Exam Prep ist eine unabhängige, private Lernhilfe und steht in keiner Verbindung zur GDWS, zu ELWIS, zum DMYV oder zum DSV. Maßgeblich ist der deutsche Text.",
        "footer": [("/hilfe", "Hilfe"), ("/datenschutz", "Datenschutz")],
    },
    "en": {
        "path": "/en", "other_path": "/", "other": "Deutsch", "other_lang": "de",
        "title": "German boating licence theory: SBF Binnen & See app",
        "description": "All 513 official questions for the German boating licence (Sportbootführerschein Binnen and See), with English translations, explanations and an exam simulation. iPhone, iPad and Android. Free to try, no subscription.",
        "nav": [("#fragen", "Sample questions"), ("#pruefung", "The exam"), ("#preise", "Prices"), ("#code", "School code")],
        "h1": "Get ready for the German boating licence theory exam",
        "lead": "All 513 official questions for Binnen (inland) and See (sea), in German as in the exam, with English underneath. Every one comes with an explanation.",
        "free": "Free to try. No subscription, no account, no ads.",
        "ios": "Download on the App Store", "android": "Get it on Google Play",
        "ios_soon": "Coming soon to the App Store", "android_soon": "Coming soon to Google Play",
        "try": "Try the sample questions",
        "shot_home": "Home screen of the app with accuracy and reviews due",
        "shot_question": "A question on sailing manoeuvres with a drawing and English translation",
        "shot_exam": "Exam simulation in the app",
        "quiz_h": "Can you answer these eight?",
        "quiz_p": "They come from the official catalogue. The exam is in German, so the English is there to help. Tap an answer.",
        "parts": {"Shared": "Basic question", "Binnen": "SBF Binnen", "Segeln": "SBF Binnen, sailing", "See": "SBF See"},
        "of": "Question {n} of {total}", "right": "Correct.", "wrong": "Not quite. The answer is: ", "next": "Next question",
        "finish": "See your result", "again": "Try again", "score": "{right} of {total} correct",
        "score_good": "Strong. The other 505 questions are waiting in the app.",
        "score_more": "That is what the app is for: it brings back the questions you do not know yet.",
        "image_alt": "Picture for the question",
        "noscript": "Please turn on JavaScript to answer the sample questions.",
        "how_h": "How you learn with the app",
        "how": [
            ("Understand, not memorise", "Each question says briefly why the right answer is right. Answers are shuffled, so you cannot learn their position."),
            ("Repeat what has not stuck", "Questions return after 1, 3, 7, 14 and 30 days. A wrong answer starts the cycle again."),
            ("See the signs, hear the signals", "Lights, buoys, boards and flags are drawn clearly and can be enlarged. Sound signals can be played."),
            ("Practise the chart tasks", "All 15 official navigation tasks for SBF See, worked through step by step with the arithmetic."),
        ],
        "exam_h": "The exam as it really runs",
        "exam_p": "The simulation uses the official composition. You get feedback only at the end.",
        "exam_head": ["Licence", "Questions", "Pass mark", "Time"],
        "exam": [
            ("Binnen, motor", "7 basic + 23 inland", "5 of 7 and 18 of 23", "45 min"),
            ("Binnen, sail", "4 basic + 14 inland + 7 sailing", "20 of 25", "35 min"),
            ("Binnen, motor and sail", "7 basic + 23 inland + 7 sailing", "5, 18 and 5", "60 min"),
            ("See", "7 basic + 23 sea, plus the navigation task", "5 of 7 and 18 of 23", "60 min"),
        ],
        "devices_h": "On the device you have with you",
        "devices": [
            ("iPhone and iPad", "With a widget, split view, and iCloud sync if you turn it on."),
            ("Android", "For phones, foldables and tablets. Your progress is part of your Android backup."),
            ("Without a connection", "The app works completely offline, on the jetty too. There is no tracking."),
            ("English and German", "Questions are in German as in the exam, with an unofficial English translation underneath if you want it."),
        ],
        "price_h": "Pay once, keep it",
        "price_p": "You buy in the app, through the App Store or Google Play. Prices are for Germany; the price shown in the store applies.",
        "prices": [
            ("Free", "€0", ["All 72 basic questions", "A sample of every topic", "Navigation task 1", "One exam simulation per licence"]),
            ("SBF Binnen", "€9.99", ["All 181 inland questions", "All 47 sailing questions", "Unlimited simulations"]),
            ("SBF Binnen + See", "€14.99", ["Everything for inland and sea", "All 15 navigation tasks", "Cheaper than buying both"]),
            ("SBF See", "€9.99", ["All 213 sea questions", "All 15 navigation tasks", "Unlimited simulations"]),
        ],
        "code_h": "Got a code from your boat school?",
        "code_p": "It unlocks the app without payment. You need the code for the system you learn on.",
        "code_label": "Enter your school code to redeem it in the store", "code_ios": "Redeem in the App Store", "code_android": "Redeem on Google Play",
        "code_empty": "Please enter your code first.",
        "code_app": "You can also do it in the app: Settings, then “Redeem school code”.",
        "code_soon": "Install the app and open Settings, then “Redeem school code”.",
        "school_h": "Do you run a boat school?",
        "school_p": "Hand the app to your students: you get codes that unlock Binnen, See or both. Tell us how many you need.",
        "school_link": "Get in touch", "help": "/support",
        "source": "The questions come from the official catalogue of the German Federal Waterways and Shipping Administration (August 2023), published on {elwis}. SBF Exam Prep is an independent, private study aid and is not affiliated with the GDWS, ELWIS, the DMYV or the DSV. English translations are unofficial; only the German text counts in the exam.",
        "footer": [("/support", "Support"), ("/privacy", "Privacy")],
    },
}
ELWIS = '<a href="https://www.elwis.de/DE/Sportschifffahrt/Sportbootfuehrerscheine/Sportbootfuehrerscheine-node.html">ELWIS</a>'

e = html.escape


def samples(lang):
    catalogue = json.load(open(os.path.join(ROOT, "shared", "sbf_exam_questions.json"), encoding="utf-8"))
    found = {q["unique_id"]: (q, s["exam_type"]) for s in catalogue["exam_sections"] for q in s["questions"]}
    out = []
    for i, key in enumerate(SAMPLES):
        q, part = found[key]
        # The catalogue lists the right answer first; shuffled the same way on every build.
        letters = list(q["options"])
        random.Random(key).shuffle(letters)
        out.append({
            "part": T[lang]["parts"][part], "nr": q["question_number"],
            "q": q["german_text"], "en": q["english_text"] if lang == "en" else "",
            "img": f"/img/{key}.png" if q.get("has_image") else "",
            "a": [{"t": q["options"][x]["german"], "en": q["options"][x]["english"] if lang == "en" else ""} for x in letters],
            "ok": letters.index(q["correct_option"]),
            "why": q[f"explanation_{lang}"],
        })
    return out


def store_button(kind, t):
    link = {"ios": APP_STORE_ID and f"https://apps.apple.com/app/id{APP_STORE_ID}",
            "android": PLAY_PACKAGE and f"https://play.google.com/store/apps/details?id={PLAY_PACKAGE}"}[kind]
    if link:
        return f'<a class="btn gold" href="{link}">{e(t[kind])}</a>'
    return f'<span class="btn soon">{e(t[kind + "_soon"])}</span>'


def code_form(t):
    buttons = []
    if APP_STORE_ID:
        buttons.append(f'<button class="btn navy" data-url="https://apps.apple.com/redeem?ctx=offercodes&amp;id={APP_STORE_ID}&amp;code=">{e(t["code_ios"])}</button>')
    if PLAY_PACKAGE:
        buttons.append(f'<button class="btn navy" data-url="https://play.google.com/redeem?code=">{e(t["code_android"])}</button>')
    if not buttons:
        return f'<p class="note">{e(t["code_soon"])}</p>'
    return f'''<form id="redeem">
<label for="school-code">{e(t["code_label"])}</label>
<input id="school-code" autocomplete="off" autocapitalize="characters" spellcheck="false">
<div class="row">{"".join(buttons)}</div>
<p id="code-error" role="alert" hidden>{e(t["code_empty"])}</p>
</form>
<p class="note">{e(t["code_app"])}</p>'''


def page(lang):
    t = T[lang]
    shot = lambda name: f'<img src="/img/{lang}-{name}.jpg" width="440" height="956" alt="{e(t["shot_" + name])}"'
    footer = t["footer"] + ([("/impressum", "Impressum")] if HAS_IMPRESSUM else [])
    ui = {k: t[k] for k in ("of", "right", "wrong", "next", "finish", "again", "score", "score_good", "score_more", "image_alt")}
    data = json.dumps({"ui": ui, "questions": samples(lang)}, ensure_ascii=False).replace("</", "<\\/")
    pairs = lambda items: "".join(f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div>" for a, b in items)
    prices = "".join(
        f'<div class="price{" best" if "+" in name else ""}"><h3>{e(name)}</h3><p class="sum">{e(price)}</p><ul>'
        + "".join(f"<li>{e(x)}</li>" for x in points) + "</ul></div>" for name, price, points in t["prices"])
    head, rows = t["exam_head"], t["exam"]
    table = "<tr>" + "".join(f'<th scope="col">{e(h)}</th>' for h in head) + "</tr>" + "".join(
        f'<tr><th scope="row">{e(r[0])}</th>' + "".join(f'<td data-label="{e(h)}">{e(c)}</td>' for h, c in zip(head[1:], r[1:])) + "</tr>" for r in rows)
    return f'''<!DOCTYPE html>
<!-- Built by tools/site/build.py: change the texts there. -->
<html lang="{lang}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["description"])}">
<link rel="canonical" href="{BASE_URL}{t["path"]}">
<link rel="alternate" hreflang="de" href="{BASE_URL}/">
<link rel="alternate" hreflang="en" href="{BASE_URL}/en">
<link rel="alternate" hreflang="x-default" href="{BASE_URL}/en">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["description"])}">
<meta property="og:type" content="website">
<meta property="og:url" content="{BASE_URL}{t["path"]}">
<meta property="og:image" content="{BASE_URL}/img/share.png">
<meta name="twitter:card" content="summary_large_image">
{f'<meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">' if APP_STORE_ID else ""}
<link rel="icon" href="/img/icon.png">
<link rel="stylesheet" href="/landing.css">
</head>
<body>
<header class="top"><div class="wrap">
<a class="brand" href="{t["path"]}"><img src="/img/icon.png" width="32" height="32" alt="">SBF Exam Prep</a>
<nav>{"".join(f'<a href="{h}">{e(x)}</a>' for h, x in t["nav"])}</nav>
<a class="lang" href="{t["other_path"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other"]}</a>
</div></header>
<main>
<section class="hero"><div class="wrap">
<div>
<h1>{e(t["h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<div class="row">{store_button("ios", t)}{store_button("android", t)}</div>
<p class="free">{e(t["free"])} <a href="#fragen">{e(t["try"])}</a></p>
</div>
<div class="phones">{shot("home")} fetchpriority="high">{shot("question")}></div>
</div></section>

<section id="fragen"><div class="wrap narrow">
<h2>{e(t["quiz_h"])}</h2>
<p>{e(t["quiz_p"])}</p>
<div id="quiz" class="quiz" aria-live="polite"><noscript>{e(t["noscript"])}</noscript></div>
</div></section>

<section class="tint"><div class="wrap">
<h2>{e(t["how_h"])}</h2>
<div class="pairs">{pairs(t["how"])}</div>
</div></section>

<section id="pruefung"><div class="wrap split">
<div>
<h2>{e(t["exam_h"])}</h2>
<p>{e(t["exam_p"])}</p>
<table>{table}</table>
</div>
<div class="phones one">{shot("exam")} loading="lazy"></div>
</div></section>

<section class="tint"><div class="wrap">
<h2>{e(t["devices_h"])}</h2>
<div class="pairs">{pairs(t["devices"])}</div>
</div></section>

<section id="preise"><div class="wrap">
<h2>{e(t["price_h"])}</h2>
<p>{e(t["price_p"])}</p>
<div class="prices">{prices}</div>
</div></section>

<section id="code" class="tint"><div class="wrap split even">
<div>
<h2>{e(t["code_h"])}</h2>
<p>{e(t["code_p"])}</p>
{code_form(t)}
</div>
<div>
<h2>{e(t["school_h"])}</h2>
<p>{e(t["school_p"])}</p>
<p><a class="btn line" href="{t["help"]}">{e(t["school_link"])}</a></p>
</div>
</div></section>
</main>
<footer><div class="wrap">
<p>{e(t["source"]).replace("{elwis}", ELWIS)}</p>
<p>© 2026 SBF Exam Prep {"".join(f'<a href="{h}">{e(x)}</a>' for h, x in footer)}</p>
</div></footer>
<script type="application/json" id="quiz-data">{data}</script>
<script src="/landing.js" defer></script>
</body>
</html>
'''


def outputs():
    pages = {"index.html": page("de"), "en.html": page("en")}
    urls = "".join(f"<url><loc>{BASE_URL}{p}</loc></url>" for p in ("/", "/en", "/hilfe", "/support"))
    pages["sitemap.xml"] = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n'
    pages["robots.txt"] = f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}/sitemap.xml\n"
    return pages


def main():
    if "--check" in sys.argv:
        stale = [n for n, text in outputs().items() if open(os.path.join(SITE, n), encoding="utf-8").read() != text]
        sys.exit(f"Out of date, run tools/site/build.py: {', '.join(stale)}" if stale else 0)
    os.makedirs(os.path.join(SITE, "img"), exist_ok=True)
    for key in SAMPLES:
        shutil.copy(os.path.join(ROOT, "shared", "assets", key.split("_")[0], f"{key}.png"), os.path.join(SITE, "img"))
    for name, text in outputs().items():
        with open(os.path.join(SITE, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
