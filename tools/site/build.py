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

import art

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SITE = os.path.join(ROOT, "sbf-hosting", "site")

# ---- The public store listings. While a value is empty its button reads "coming soon"
# and school codes for that store are explained instead of linked.
APP_STORE_ID = "6762590858"  # the number in https://apps.apple.com/app/id<number>
PLAY_PACKAGE = "ai.biniam.sbfexamprep"  # the applicationId, once the listing is public
BASE_URL = "https://sbf-exam-prep.fidel-quest.workers.dev"  # the site's own domain, without a slash at the end
HAS_IMPRESSUM = os.path.exists(os.path.join(SITE, "impressum.html"))

SAMPLES = ["shared_030", "binnen_200", "see_195", "shared_024", "see_104", "binnen_180", "see_284", "segeln_295"]

# The boards on the blue band: catalogue pictures that are not among the sample questions.
BOARDS = ["shared_022", "shared_019", "shared_017", "shared_021", "shared_026", "see_176"]
SIGNALS = ["-", "....", ".-.."]  # see SoundSignalPlayer.swift: "." is a short blast, "-" a prolonged one
REPEATS = [1, 3, 7, 14, 30]
# For each exam: the parts with their number of questions and how many must be right.
EXAMS = [
    [("basic", 7, 5), ("binnen", 23, 18)],
    [("basic", 4, 0), ("binnen", 14, 0), ("sail", 7, 0)],
    [("basic", 7, 5), ("binnen", 23, 18), ("sail", 7, 5)],
    [("basic", 7, 5), ("see", 23, 18)],
]

T = {
    "de": {
        "path": "/", "other_path": "/en", "other": "English", "other_lang": "en",
        "title": "Sportbootführerschein Theorie lernen: SBF Binnen & See App",
        "description": "Alle 513 amtlichen Fragen für den Sportbootführerschein Binnen (Motor und Segel) und See mit Erklärungen und Prüfungssimulation. Für iPhone, iPad und Android. Kostenlos testen, kein Abo.",
        "nav": [("#fragen", "Probefragen"), ("#pruefung", "Prüfung"), ("#preise", "Preise"), ("#code", "Schulcode")],
        "h1": "Sportbootführerschein lernen, bis jede Tonne sitzt",
        "marks": [
            ("port", "Rote Tonne, Zylinder", "Sie bezeichnet die Backbordseite des Fahrwassers."),
            ("special", "Gelbe Tonne, Kreuz", "Sie kennzeichnet besondere Gebiete und Stellen. Was genau gilt, steht in der Seekarte."),
            ("middle", "Rot-weiß gestreift, roter Ball", "Sie kennzeichnet die Mitte von Schifffahrtswegen."),
            ("north", "Schwarz über Gelb, beide Kegel nach oben", "Gefahrenstelle, Nordquadrant: nördlich passieren."),
            ("starboard", "Grüne Tonne, Kegel", "Sie bezeichnet die Steuerbordseite des Fahrwassers."),
        ],
        "marks_h": "Tonnen im Fahrwasser: antippen für die Bedeutung",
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
        "boards_h": "Am Ufer steht nicht dabei, was sie bedeuten",
        "boards": ["Ankern verboten", "Sog und Wellenschlag vermeiden", "Überholverbot", "Halt vor Brücke, Sperrwerk oder Schleuse", "Ende der Gebots- oder Verbotsstrecke", "Höchstens 12 km/h"],
        "boards_p": "In der App siehst du alle Tafeln, Lichter, Flaggen und Tonnen des Katalogs groß und klar gezeichnet.",
        "signal_h": "Hör mal, was die Brücke sagt",
        "signal_p": "Schallsignale lernst du mit den Ohren, nicht als Strichliste. In der App spielst du jedes ab, hier schon mal drei.",
        "signals": [("Ein langer Ton", "Achtung. Zum Beispiel vor unübersichtlichen Stellen."),
                    ("Vier kurze Töne", "Brücke, Sperrwerk oder Schleuse kann vorübergehend nicht geöffnet werden."),
                    ("Kurz, lang, kurz, kurz", "Die Polizei fordert zum Anhalten auf.")],
        "play": "Signal abspielen",
        "why_h": "Verstehen, dann behalten",
        "why_p": "Zu jeder Frage steht, warum die Antwort stimmt. Die Antworten sind gemischt, damit du dir nicht die Position merkst.",
        "repeat_p": "Was du richtig hast, kommt nach 1, 3, 7, 14 und 30 Tagen wieder. Nach einer falschen Antwort geht es von vorn los.",
        "day": "Tag {n}", "today": "Heute",
        "chart_h": "Die Seekarte, Schritt für Schritt",
        "chart_p": "Alle 15 amtlichen Navigationsaufgaben für den SBF See, mit Rechenweg. Aufgabe 1 ist kostenlos und beginnt so: Um 10:00 Uhr mit 8 Knoten von der Tonne TG19/Weser 2 zur Ansteuerungstonne ST.",
        "chart_alt": "Skizze einer Seekarte mit Kurslinie von TG19/Weser 2 nach ST, rechtweisender Kurs 79 Grad",
        "chart_steps": [("Kurs", "79°"), ("Distanz", "6,1 sm"), ("Fahrzeit", "46 min")],
        "chart_note": "Skizze, nicht zur Navigation geeignet.",
        "exam_h": "Die Prüfung, wie sie wirklich abläuft",
        "exam_p": "Die Simulation nutzt die amtliche Zusammensetzung. Rückmeldung gibt es erst am Ende.",
        "exam_parts": {"basic": "Basis", "binnen": "Binnen", "see": "See", "sail": "Segeln"},
        "exam_note": "Ein Kästchen ist eine Frage. Die gefüllten musst du mindestens richtig haben.",
        "exam": [
            ("Binnen, Motor", "45 min", ""),
            ("Binnen, Segel", "35 min", "20 von 25 richtig, egal aus welchem Teil"),
            ("Binnen, Motor und Segel", "60 min", ""),
            ("See", "60 min", "dazu eine Navigationsaufgabe"),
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
            ("Kostenlos", "0 €", "Alle 72 Basisfragen, Fragen aus jedem Thema, Navigationsaufgabe 1 und eine Prüfungssimulation je Schein."),
            ("SBF Binnen", "9,99 €", "Alle 181 Binnenfragen und 47 Segelfragen, Prüfungssimulationen ohne Limit."),
            ("SBF See", "9,99 €", "Alle 213 Seefragen und 15 Navigationsaufgaben, Prüfungssimulationen ohne Limit."),
            ("SBF Binnen + See", "14,99 €", "Alles zusammen, 4,99 € günstiger als einzeln."),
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
        "h1": "Learn for the German boating licence until every buoy makes sense",
        "marks": [
            ("port", "Red buoy, cylinder", "It marks the port side of the fairway."),
            ("special", "Yellow buoy, cross", "It marks special areas and places. The chart says what applies there."),
            ("middle", "Red and white stripes, red ball", "It marks the middle of a shipping route."),
            ("north", "Black over yellow, both cones up", "Danger, north quadrant: pass to the north of it."),
            ("starboard", "Green buoy, cone", "It marks the starboard side of the fairway."),
        ],
        "marks_h": "Buoys in the fairway: tap one for its meaning",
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
        "boards_h": "On the bank, nobody tells you what they mean",
        "boards": ["No anchoring", "Avoid suction and wash", "No overtaking", "Stop before a bridge, barrier or lock", "End of a rule or ban", "12 km/h at most"],
        "boards_p": "The app shows every board, light, flag and buoy of the catalogue, large and clearly drawn.",
        "signal_h": "Listen to what the bridge is saying",
        "signal_p": "You learn sound signals with your ears, not as a list of dashes. The app plays every one of them; here are three.",
        "signals": [("One prolonged blast", "Attention. For example before a blind bend."),
                    ("Four short blasts", "The bridge, barrier or lock cannot be opened for now."),
                    ("Short, long, short, short", "The police are telling you to stop.")],
        "play": "Play the signal",
        "why_h": "Understand it, then keep it",
        "why_p": "Each question says why the answer is right. The answers are shuffled, so you cannot learn their position.",
        "repeat_p": "What you got right returns after 1, 3, 7, 14 and 30 days. A wrong answer starts the cycle again.",
        "day": "Day {n}", "today": "Today",
        "chart_h": "The sea chart, step by step",
        "chart_p": "All 15 official navigation tasks for SBF See, with the working shown. Task 1 is free and begins like this: at 10:00, at 8 knots, from buoy TG19/Weser 2 to the landfall buoy ST.",
        "chart_alt": "Sketch of a sea chart with the course line from TG19/Weser 2 to ST, true course 79 degrees",
        "chart_steps": [("Course", "79°"), ("Distance", "6.1 nm"), ("Time", "46 min")],
        "chart_note": "A sketch, not for navigation.",
        "exam_h": "The exam as it really runs",
        "exam_p": "The simulation uses the official composition. You get feedback only at the end.",
        "exam_parts": {"basic": "Basic", "binnen": "Inland", "see": "Sea", "sail": "Sailing"},
        "exam_note": "One box is one question. The filled ones are the least you need to get right.",
        "exam": [
            ("Binnen, motor", "45 min", ""),
            ("Binnen, sail", "35 min", "20 of 25 correct, from any part"),
            ("Binnen, motor and sail", "60 min", ""),
            ("See", "60 min", "plus one navigation task"),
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
            ("Free", "€0", "All 72 basic questions, some from every topic, navigation task 1 and one exam simulation per licence."),
            ("SBF Binnen", "€9.99", "All 181 inland and 47 sailing questions, unlimited exam simulations."),
            ("SBF See", "€9.99", "All 213 sea questions and 15 navigation tasks, unlimited exam simulations."),
            ("SBF Binnen + See", "€14.99", "Everything together, €4.99 less than buying both."),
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
        return f'<a class="btn" href="{link}">{e(t[kind])}</a>'
    return f'<span class="btn soon">{e(t[kind + "_soon"])}</span>'


def code_form(t):
    buttons = []
    if APP_STORE_ID:
        buttons.append(f'<button class="btn" data-url="https://apps.apple.com/redeem?ctx=offercodes&amp;id={APP_STORE_ID}&amp;code=">{e(t["code_ios"])}</button>')
    if PLAY_PACKAGE:
        buttons.append(f'<button class="btn" data-url="https://play.google.com/redeem?code=">{e(t["code_android"])}</button>')
    if not buttons:
        return f'<p class="note">{e(t["code_soon"])}</p>'
    return f'''<form id="redeem">
<label for="school-code">{e(t["code_label"])}</label>
<input id="school-code" autocomplete="off" autocapitalize="characters" spellcheck="false">
<div class="row">{"".join(buttons)}</div>
<p id="code-error" role="alert" hidden>{e(t["code_empty"])}</p>
</form>
<p class="note">{e(t["code_app"])}</p>'''


def board(key, name):
    return f'<li><img src="/img/{key}.png" alt="" loading="lazy"><span>{e(name)}</span></li>'


def exam_row(row, parts, t):
    name, time, note = row
    boxes = []
    for part, total, needed in parts:
        # Sailing alone has one pass mark for all its questions together: 20 of 25.
        pass_mark = f"{needed}/{total}" if needed else str(total)
        cells = "".join(f'<i class="{"on" if i < needed else ""}"></i>' for i in range(total))
        boxes.append(f'<div class="part {part}"><span class="boxes" aria-hidden="true">{cells}</span><span>{e(t["exam_parts"][part])} {pass_mark}</span></div>')
    note = f'<p class="extra">{e(note)}</p>' if note else ""
    return f'<li><h3>{e(name)}</h3><p class="time">{e(time)}</p><div class="parts">{"".join(boxes)}</div>{note}</li>'


def page(lang):
    t = T[lang]
    shot = lambda name, extra="": f'<img src="/img/{lang}-{name}.jpg" width="440" height="956" alt="{e(t["shot_" + name])}" loading="lazy"{extra}>'
    footer = t["footer"] + ([("/impressum", "Impressum")] if HAS_IMPRESSUM else [])
    ui = {k: t[k] for k in ("of", "right", "wrong", "next", "finish", "again", "score", "score_good", "score_more", "image_alt")}
    data = json.dumps({"ui": ui, "questions": samples(lang)}, ensure_ascii=False).replace("</", "<\\/")
    marks = "".join(
        f'<button type="button" class="mark {kind}" aria-pressed="{"true" if i == 0 else "false"}" aria-label="{e(name)}" data-name="{e(name)}" data-text="{e(text)}">{art.buoy(kind)}</button>'
        for i, (kind, name, text) in enumerate(t["marks"]))
    signals = "".join(
        f'<li><button type="button" data-signal="{pattern}" aria-label="{e(t["play"])}: {e(name)}">{art.signal(pattern)}</button><h3>{e(name)}</h3><p>{e(text)}</p></li>'
        for pattern, (name, text) in zip(SIGNALS, t["signals"]))
    repeats = f'<li style="--day:0;--i:0"><span>{e(t["today"])}</span></li>' + "".join(
        f'<li style="--day:{n};--i:{i}"><span>{e(t["day"].format(n=n))}</span></li>' for i, n in enumerate(REPEATS, 1))
    prices = "".join(
        f'<li><h3>{e(name)}</h3><p>{e(points)}</p><p class="sum">{e(price)}</p></li>'
        for name, price, points in t["prices"])
    devices = "".join(f"<div><h3>{e(a)}</h3><p>{e(b)}</p></div>" for a, b in t["devices"])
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
<meta property="og:image" content="{BASE_URL}/img/share-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
{f'<meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">' if APP_STORE_ID else ""}
<link rel="icon" href="/img/icon.png">
<link rel="preload" href="/fonts/D-DINCondensed-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/landing.css">
</head>
<body>
<div class="hero">
<header class="wrap">
<a class="brand" href="{t["path"]}">SBF Exam Prep</a>
<nav>{"".join(f'<a href="{h}">{e(x)}</a>' for h, x in t["nav"])}</nav>
<a class="lang" href="{t["other_path"]}" hreflang="{t["other_lang"]}" lang="{t["other_lang"]}">{t["other"]}</a>
</header>
<div class="wrap pitch">
<h1>{e(t["h1"])}</h1>
<p class="lead">{e(t["lead"])}</p>
<div class="row">{store_button("ios", t)}{store_button("android", t)}</div>
<p class="free">{e(t["free"])}</p>
</div>
{art.coast()}
<section class="fairway" aria-label="{e(t["marks_h"])}">
<div class="marks">{marks}</div>
<div class="wrap legend" aria-live="polite"><p id="mark-name">{e(t["marks"][0][1])}</p><p id="mark-text">{e(t["marks"][0][2])}</p></div>
</section>
</div>

<main>
<section id="fragen"><div class="wrap">
<h2>{e(t["quiz_h"])}</h2>
<p class="intro">{e(t["quiz_p"])}</p>
<div id="quiz" class="quiz"><noscript>{e(t["noscript"])}</noscript></div>
</div></section>

<section class="boards"><div class="wrap">
<h2>{e(t["boards_h"])}</h2>
<ul>{"".join(board(k, n) for k, n in zip(BOARDS, t["boards"]))}</ul>
<p>{e(t["boards_p"])}</p>
</div></section>

<section class="signals"><div class="wrap">
<div><h2>{e(t["signal_h"])}</h2>
<p>{e(t["signal_p"])}</p></div>
<ul>{signals}</ul>
</div></section>

<section class="learn"><div class="wrap">
<h2>{e(t["why_h"])}</h2>
<div class="two"><p>{e(t["why_p"])}</p><p>{e(t["repeat_p"])}</p></div>
<ol class="repeat">{repeats}</ol>
<div class="task">
<div><h2>{e(t["chart_h"])}</h2>
<p>{e(t["chart_p"])}</p>
<dl>{"".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in t["chart_steps"])}</dl></div>
<figure>{art.chart(79, "TG19/Weser 2", "ST", e(t["chart_alt"]))}<figcaption>{e(t["chart_note"])}</figcaption></figure>
</div>
</div></section>

<section class="water"><div class="wrap">
<div><h2>{e(t["devices_h"])}</h2>
<div class="devices">{devices}</div></div>
<div class="shots">{shot("question")}{shot("home")}{shot("exam")}</div>
</div></section>

<section id="pruefung"><div class="wrap">
<h2>{e(t["exam_h"])}</h2>
<p class="intro">{e(t["exam_p"])} {e(t["exam_note"])}</p>
<ul class="exams">{"".join(exam_row(row, parts, t) for row, parts in zip(t["exam"], EXAMS))}</ul>
</div></section>

<section id="preise"><div class="wrap">
<h2>{e(t["price_h"])}</h2>
<ul class="prices">{prices}</ul>
<p class="note">{e(t["price_p"])}</p>
</div></section>

<section id="code"><div class="wrap">
<div>
<h2>{e(t["code_h"])}</h2>
<p>{e(t["code_p"])}</p>
{code_form(t)}
</div>
<div>
<h2>{e(t["school_h"])}</h2>
<p>{e(t["school_p"])}</p>
<p><a class="btn" href="{t["help"]}">{e(t["school_link"])}</a></p>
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
    for key in SAMPLES + BOARDS:
        shutil.copy(os.path.join(ROOT, "shared", "assets", key.split("_")[0], f"{key}.png"), os.path.join(SITE, "img"))
    for name, text in outputs().items():
        with open(os.path.join(SITE, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
