"""All the club content. Edit this file, then run: python build.py"""
from datetime import date

CLUB = {
    "name": "Hellbound FC",
    "short": "Hellbound",
    # Optional details: fill them in to show them on the site, leave empty to hide.
    "nickname": "",
    "founded": None,  # e.g. 2019
    "ground": "",  # home ground
    "city": "",
    "email": "shiveshpandey128@gmail.com",
    "phone": "",
    # Contact form: paste a Formspree form URL (https://formspree.io/f/xxxx) to
    # receive messages by email. Without it, "Send" opens the visitor's email
    # app addressed to "email" above. With neither, the form is hidden.
    "form_endpoint": "",
}

# The squad. "position" decides the group on the home page (Goalkeeper, Defender,
# Midfielder or Forward); "role" is the more specific label shown on the card.
# Optional extras: "number", "nationality", "age", and season stats
# ("apps", "goals", "assists", "clean_sheets" for keepers).
# Photos: upload "<Full Name>-<position>.jpeg" to static/img/staff/ and run
# python tools/make_portraits.py to create the matching passport-style portrait.
PLAYERS = [
    {"name": "Pradip Lama", "position": "Goalkeeper", "role": "Goalkeeper"},
    {"name": "Aashik Joshi", "position": "Defender", "role": "Centre-Back"},
    {"name": "Sambhu Tamang", "position": "Defender", "role": "Centre-Back"},
    {"name": "Dilip Tamang", "position": "Defender", "role": "Defender"},
    {"name": "Saran Thakuri", "position": "Defender", "role": "Defender"},
    {"name": "Tanka Bhattrai", "position": "Defender", "role": "Defender"},
    {"name": "Vikas", "position": "Defender", "role": "Defender"},
    {"name": "Sudeep Thakuri", "position": "Midfielder", "role": "Midfielder"},
    {"name": "Aayush Tamang", "position": "Forward", "role": "Winger"},
    {"name": "Amrit Khadka", "position": "Forward", "role": "Winger"},
    {"name": "Aditya Chaudhary", "position": "Forward", "role": "Forward"},
    {"name": "Sudip Gharti", "position": "Forward", "role": "Striker"},
    {"name": "Sudip SK", "position": "Forward", "role": "Second Striker"},
]

for _p in PLAYERS:
    _p["slug"] = _p["name"].lower().replace(" ", "-")
    _p["initials"] = "".join(part[0] for part in _p["name"].split())

POSITIONS = ["Goalkeeper", "Defender", "Midfielder", "Forward"]

# Manager and coach. Optional extras: "phone", "nationality", "since",
# "previous", "licence", "bio" and "quote" – anything left out is simply not shown.
STAFF = [
    {"name": "Shivesh Pandey", "role": "Manager", "phone": "+91 80093 59693"},
    {"name": "Kishan Maan", "role": "Head Coach", "phone": "+91 96215 93053"},
]

for _s in STAFF:
    _s["slug"] = _s["name"].lower().replace(" ", "-")
    _s["initials"] = "".join(part[0] for part in _s["name"].split())

CLUB["manager"] = next((s["name"] for s in STAFF if s["role"] == "Manager"), "")
CLUB["coach"] = next((s["name"] for s in STAFF if "Coach" in s["role"]), "")
CLUB["contacts"] = [s for s in STAFF if s.get("phone")]  # shown in the footer and on the contact page

# Photo albums, newest first. Each album's photos (.jpg, .jpeg, .png, .webp) and
# videos (.mp4) live in static/img/gallery/<folder>/. "title" and "description"
# are free text. For a single match you can also add "opponent", "date",
# "home" (True/False), "competition", "score_for" and "score_against" to show
# the scoreline and result.
MATCH_GALLERY = [
    {"folder": "tournament-highlights", "title": "Tournament Highlights",
     "description": "Team line-ups, trophy celebrations and match-day moments."},
    {"folder": "match-action", "title": "Match Action",
     "description": "On the pitch, on the stream, and lifting the cup."},
    {"folder": "team-and-trophies", "title": "Team & Trophies",
     "description": "Silverware, squad photos and nights on the turf."},
]

for _m in MATCH_GALLERY:
    if "score_for" in _m and "score_against" in _m:
        _diff = _m["score_for"] - _m["score_against"]
        _m["outcome"] = "Win" if _diff > 0 else "Loss" if _diff < 0 else "Draw"
