#!/usr/bin/env python3
"""Static site generator for shubhendragautam.com.

Run:  python3 build.py
Output goes to ./public (plain HTML, no JavaScript needed to read any page).
Edit the content blocks below, then re-run.
"""
import html
import json
import re
import shutil
from pathlib import Path

DOMAIN = "https://shubhendragautam.com"
OUT = Path(__file__).parent / "public"
TODAY = "2026-12-20"
CONTACT_EMAIL = "shubhendra@trado.trade"  # TODO: confirm the address before launch

PROFILES = [
    ("LinkedIn", "https://www.linkedin.com/in/shubhendragautam/"),
    ("X", "https://x.com/Shubhendra_07"),
    ("GitHub", "https://github.com/shubhendrag1"),
    ("Instagram", "https://www.instagram.com/shubhendra_gautam_/"),
    ("YouTube", "https://www.youtube.com/@shubhendragautam"),
    ("TRADO", "https://www.trado.trade"),
    ("Connect by TRADO", "https://connect.trado.trade"),
    ("Strategy Lab", "https://algo.trado.trade"),
    ("TRADO x WazirX", "https://wazirx.trado.trade"),
]

NAV = [
    ("About", "/about/"),
    ("Journey", "/journey/"),
    ("TRADO", "/trado/"),
    ("Writing", "/writing/"),
    ("Photos", "/gallery/"),
    ("Press", "/press/"),
    ("Contact", "/contact/"),
]

# ---------------------------------------------------------------- things to keep adding to
#
# PHOTOS: put the image file in assets/gallery/, then add a line to an album below
# (or add a new album for a new event). Newest album first.
#   album = (title, date, one-line description, [(filename, description of the photo), ...])
#   add "wide" as a fifth item for an album of landscape (group) photos;
#   in a wide album, add "tall" as a third item to an upright photo
GALLERY = [
    ("With the 100X.VC team", "July 2026",
     "Catching up with the team at 100X.VC, our first investor, to share where TRADO stands.",
     [("trado-founders-with-100x-vc-team-2026.jpg", "Shubhendra Gautam and the TRADO founders with the 100X.VC team in July 2026")],
     "wide"),
    ("Founder portraits", "TRADO office, 2026",
     "Official portraits. Free to use with stories about Shubhendra or TRADO.",
     [("shubhendra-gautam-founder-ceo-trado-closeup.jpg", "Shubhendra Gautam, Founder and CEO of TRADO, close-up portrait"),
      ("shubhendra-gautam-trado-founder-arms-crossed.jpg", "Shubhendra Gautam standing with arms crossed at the TRADO office"),
      ("shubhendra-gautam-trado-office-standing.jpg", "Shubhendra Gautam standing in the corridor of the TRADO office"),
      ("shubhendra-gautam-trado-office-seated.jpg", "Shubhendra Gautam seated on a stool at the TRADO office")]),
    ("The TRADO founders", "Team shoot",
     "The four of us who build TRADO, in the black tees we ended up wearing everywhere.",
     [("trado-founders-office.jpg", "The four TRADO founders standing together at the office"),
      ("trado-founders-brick-wall.jpg", "The four TRADO founders with arms crossed against a brick wall"),
      ("trado-founders-close-up.jpg", "Close-up of the four TRADO founders in TRADO t-shirts")],
     "wide"),
    ("Corporate Connect 3.0 at IIT Ropar", "Rupnagar, April 2025",
     "Back on campus as an industry delegate, hosted by the Department of Electrical Engineering. Photos: IIT Ropar.",
     [("iit-ropar-corporate-connect-2025-delegates.jpg", "Industry delegates at Corporate Connect 3.0, IIT Ropar, April 2025"),
      ("iit-ropar-corporate-connect-2025-with-students.jpg", "Delegates and students together at Corporate Connect 3.0, IIT Ropar"),
      ("iit-ropar-corporate-connect-2025-campus-evening.jpg", "Corporate Connect 3.0 delegates on the IIT Ropar campus in the evening")],
     "wide"),
    ("Director's Meet at IIT Ropar", "Corporate Connect 3.0, April 2025",
     "Around the board-room table with Prof. Rajeev Ahuja, Director of IIT Ropar, who handed each industry delegate a memento. Photos: IIT Ropar.",
     [("shubhendra-gautam-memento-directors-meet-iit-ropar.jpg", "Shubhendra Gautam receiving a memento from Prof. Rajeev Ahuja, Director of IIT Ropar, at the Director's Meet during Corporate Connect 3.0"),
      ("iit-ropar-corporate-connect-2025-directors-meet.jpg", "Industry delegates at the Director's Meet in the IIT Ropar board room during Corporate Connect 3.0"),
      ("shubhendra-gautam-directors-meet-iit-ropar.jpg", "Shubhendra Gautam at the board-room table during the Director's Meet at IIT Ropar")],
     "wide"),
    ("100X.VC Class 12 Pitch Day at BSE", "Mumbai, January 2025",
     "Pitching TRADO to investors at the BSE International Convention Hall with the rest of the 100X.VC Class 12 cohort, plus a photo with Ninad Karpe, Founder and Partner at 100X.VC.",
     [("trado-pitch-100x-vc-class-12-pitch-day-bse.jpg", "Shubhendra Gautam pitching TRADO from the podium at the 100X.VC Class 12 VC Pitch Day, BSE, Mumbai", "tall"),
      ("shubhendra-gautam-with-founders-100x-vc-pitch-day.jpg", "Shubhendra Gautam and fellow founders with Ninad Karpe, Founder and Partner at 100X.VC, around the Class 12 Pitch Day", "tall"),
      ("shubhendra-gautam-dalal-street-mumbai.jpg", "Shubhendra Gautam on Dalal Street, Mumbai, outside BSE", "tall"),
      ("shubhendra-gautam-on-stage-bse-pitch-day.jpg", "Shubhendra Gautam on the BSE stage at the 100X.VC Class 12 Pitch Day"),
      ("trado-founders-100x-vc-class-12-pitch-day.jpg", "The TRADO founders at the 100X.VC Class 12 Pitch Day"),
      ("trado-founders-at-bse-mumbai.jpg", "The TRADO founders in front of the BSE emblem in Mumbai"),
      ("trado-founders-pointing-at-trado-logo-pitch-day.jpg", "The TRADO founders pointing at the TRADO logo on the 100X.VC Pitch Day backdrop"),
      ("100x-vc-class-12-founders-pitch-day-bse.jpg", "Founders of the 100X.VC Class 12 cohort at the Pitch Day"),
      ("bse-international-convention-hall-100x-vc-pitch-day.jpg", "The BSE International Convention Hall set up for the 100X.VC Class 12 Pitch Day")],
     "wide"),
    ("Global Fintech Fest 2024", "Mumbai, August 2024",
     "Three days at India's largest fintech gathering, the year TRADO went there to meet the industry. On the exhibition floor I met Pravin Jadhav, founder and CEO of Dhan.",
     [("global-fintech-fest-2024-main-stage.jpg", "The main stage at Global Fintech Fest 2024 in Mumbai"),
      ("shubhendra-gautam-global-fintech-fest-2024.jpg", "Shubhendra Gautam with Pravin Jadhav, founder and CEO of Dhan, at Global Fintech Fest 2024"),
      ("global-fintech-fest-2024-panel-session.jpg", "A panel session at Global Fintech Fest 2024"),
      ("global-fintech-fest-2024-hall.jpg", "The conference hall at Global Fintech Fest 2024")],
     "wide"),
]

# VIDEOS: add a line for each talk, podcast or explainer. The Videos page and its menu
# link appear by themselves once this list has at least one entry.
#   video = (title, date, one-line description, YouTube video id)   e.g. the id is dQw4w9WgXcQ
#   in https://www.youtube.com/watch?v=dQw4w9WgXcQ
VIDEOS = [
]
if VIDEOS:
    NAV.insert(4, ("Videos", "/videos/"))

PERSON = {
    "image": {"@type": "ImageObject", "url": DOMAIN + "/assets/shubhendra-gautam-founder-ceo-trado.jpg", "width": 1200, "height": 1200, "caption": "Shubhendra Gautam, Founder and CEO of TRADO"},
    "@type": "Person",
    "@id": f"{DOMAIN}/#person",
    "name": "Shubhendra Gautam",
    "givenName": "Shubhendra",
    "familyName": "Gautam",
    "url": f"{DOMAIN}/",
    "jobTitle": "Founder & CEO",
    "description": (
        "Shubhendra Gautam is an Indian technology entrepreneur, IIT Ropar alumnus, "
        "and Founder & CEO of TRADO, an algorithmic trading technology platform for "
        "crypto and derivatives traders."
    ),
    "nationality": {"@type": "Country", "name": "India"},
    "worksFor": {
        "@type": "Organization",
        "@id": "https://www.trado.trade/#org",
        "name": "TRADO",
        "legalName": "Windigotrade Pvt Ltd",
        "url": "https://www.trado.trade",
    },
    "alumniOf": {
        "@type": "CollegeOrUniversity",
        "name": "Indian Institute of Technology Ropar",
        "sameAs": "https://en.wikipedia.org/wiki/Indian_Institute_of_Technology_Ropar",
    },
    "knowsAbout": [
        "Algorithmic trading",
        "Trading automation",
        "Cryptocurrency derivatives",
        "Financial technology",
        "Robotics",
    ],
    "sameAs": [
        "https://www.linkedin.com/in/shubhendragautam/",
        "https://github.com/shubhendrag1",
        "https://x.com/Shubhendra_07",
        "https://www.instagram.com/shubhendra_gautam_/",
        "https://www.youtube.com/@shubhendragautam",
        "https://inc42.com/person/shubhendra-gautam/",
    ],
}

FOOTER_LINE = (
    "Shubhendra Gautam is the Founder &amp; CEO of TRADO (Windigotrade Pvt Ltd). "
    "TRADO is a technology platform, not a broker, exchange or custodian. "
    "Nothing on this site is investment advice."
)


# ---------------------------------------------------------------- helpers

def md(text: str) -> str:
    """Tiny markdown: '## ' headings, '- ' bullets, **bold**, [text](url), paragraphs."""
    def inline(s: str) -> str:
        s = html.escape(s, quote=False)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)
        return s

    out, bullets = [], []

    def flush():
        if bullets:
            out.append("<ul>" + "".join(f"<li>{b}</li>" for b in bullets) + "</ul>")
            bullets.clear()

    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().split("\n")
        if all(l.startswith("- ") for l in lines):
            bullets.extend(inline(l[2:]) for l in lines)
            continue
        flush()
        if block.startswith("## "):
            title = block[3:].strip()
            slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
            out.append(f'<h2 id="{slug}">{inline(title)}</h2>')
        elif block.startswith("> "):
            out.append(f'<p class="pull">{inline(block[2:].strip())}</p>')
        elif block.startswith("### "):
            out.append(f"<h3>{inline(block[4:].strip())}</h3>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    flush()
    return "\n".join(out)


def breadcrumb(name: str, path: str) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": f"{DOMAIN}/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": f"{DOMAIN}{path}"},
        ],
    }


# ---------------------------------------------------------------- content

BIO_ONE = (
    "Shubhendra Gautam is an Indian technology entrepreneur, IIT Ropar alumnus, and "
    "Founder & CEO of TRADO, an algorithmic trading technology platform for crypto and "
    "derivatives traders."
)

BIO_50 = (
    "Shubhendra Gautam is the Founder & CEO of TRADO, an algo trading and AI automation platform "
    "for Indian and crypto derivatives traders, with crypto futures automation for CoinDCX and WazirX. An electrical engineering graduate "
    "of IIT Ropar, he started in robotics before moving to real-time trading systems. TRADO "
    "is backed by 100X.VC and is an official automation and API trading partner of CoinDCX and WazirX."
)

BIO_150 = """
Shubhendra Gautam is an Indian technology entrepreneur and the Founder & CEO of TRADO, an algorithmic trading technology platform operated by Windigotrade Pvt Ltd from the Research Park at IIT Gandhinagar.

He studied electrical engineering at IIT Ropar (B.Tech, 2017-2021), where he represented the Robotics Club and led the institute's contingent at the Inter IIT Tech Meet. As a student he co-founded Zynix Technoking, an AI and mixed-reality startup whose voice-controlled smart mirror was featured by HuffPost India in 2019.

He launched TRADO in 2023 and built it with three IIT Ropar batchmates, first as a fast execution terminal for Indian derivatives traders and now as an algo trading and AI automation platform for the Indian and crypto derivatives markets, where traders backtest and execute strategies and trade from a scalping terminal built for algo and API trading. Its no-code, low-latency platform gives traders AI automation tools, an algo strategy marketplace and a copy trading feature for creating their own copy trading groups, all running in a trader's own account: Connect by TRADO (connect.trado.trade) for CoinDCX, TRADO x WazirX (wazirx.trado.trade) for WazirX, Strategy Lab (algo.trado.trade) for creating, backtesting and automating strategies, and trado.trade for the Indian derivatives market.

TRADO is backed by 100X.VC (Cohort 12, January 2025), recognised by Startup India, and is an official automation and API trading partner of CoinDCX and WazirX, both FIU-registered exchanges, and supplies algo and quant strategies to these official algo partners. TRADO is a technology platform, not a broker, exchange or custodian.
"""

BIO_400 = """
## Biography

Shubhendra Gautam works on the systems that turn a trading idea into a live order: signal handling, order execution, strategy automation and backtesting.

**Education and early work.** Shubhendra studied electrical engineering at the Indian Institute of Technology Ropar, graduating with a B.Tech in 2021. His interests at IIT Ropar were robotics, drones and embedded systems. He served as Representative of the Robotics Club and Co-Representative of the Aeromodelling Club, led the institute's contingent at the Inter IIT Tech Meet in 2019, and headed the Startup Conclave at Advitiya, the institute's technical festival. In 2018 he completed a summer research internship on a wearable upper-limb exoskeleton.

**First company.** In 2019, while still a student, he co-founded Zynix Technoking Pvt Ltd. Its first product was a voice-controlled smart mirror built on a Raspberry Pi. [HuffPost India](https://www.huffingtonpost.in/entry/punjab-s-young-tech-founders-take-on-everything-from-fastag-to-army-weapons_in_5df0d521e4b06a50a2e79823) featured the project in December 2019 in a report on young technology founders from IIT Ropar.

**TRADO.** Shubhendra launched TRADO in November 2023 with Ashish Bedi (COO), as a scalping terminal on a single broker. In February 2024 the company moved to IIT Gandhinagar, where two more IIT Ropar batchmates, Adarsh Kumar (CTO) and Vivek Yadav (CFO), joined as co-founders. They built the first product, TRADO Terminal, because existing terminals were too slow for options scalping. The terminal went on to connect with eight Indian brokers.

TRADO then moved into crypto. Connect by TRADO (connect.trado.trade) is a no-code, low-latency algo trading platform with AI automation tools, an algo strategy marketplace and a feature for creating copy trading groups, built for CoinDCX traders. TRADO x WazirX (wazirx.trado.trade) brings the same platform to WazirX traders, and trado.trade serves the Indian derivatives market. TRADO is an official automation and API trading partner of both FIU-registered exchanges, supplies algo and quant strategies to these official algo partners, and runs Strategy Lab (algo.trado.trade), its AI-powered, no-code platform for creating, backtesting and automating strategies for the crypto futures market.

TRADO joined 100X.VC's twelfth cohort in January 2025 and is recognised under the Government of India's Startup India programme. The company is a technology provider. Orders are placed in the trader's own exchange or broker account, and TRADO is not a broker, an exchange or a custodian.

**Writing and interests.** Shubhendra writes about crypto market structure, Indian crypto taxation, trading automation and the use of AI in strategy research.
"""

FACTS = [
    ("Full name", "Shubhendra Gautam"),
    ("Role", "Founder &amp; CEO, TRADO"),
    ("Company", "TRADO, operated by Windigotrade Pvt Ltd"),
    ("Education", "B.Tech, Electrical Engineering, IIT Ropar (2017-2021)"),
    ("Fields", "Algorithmic trading, crypto trading infrastructure, fintech, robotics"),
    ("Based in", "India"),
    ("Earlier venture", "Zynix Technoking Pvt Ltd (2019)"),
]

FAQ = [
    ("Who is Shubhendra Gautam?",
     "An Indian technology entrepreneur, IIT Ropar alumnus, and the Founder & CEO of TRADO."),
    ("What is TRADO?",
     "An advanced trading technology provider. It gives traders AI automation tools, a no-code "
     "low-latency algo trading platform, an algo strategy marketplace and a copy trading feature for running your own copy trading groups, with every "
     "order placed in the trader's own exchange or broker account."),
    ("Is TRADO a broker?",
     "No. TRADO is software. It does not hold customer funds and is not a broker, exchange or custodian."),
    ("Who founded TRADO?",
     "Shubhendra Gautam (CEO), Adarsh Kumar (CTO), Ashish Bedi (COO) and Vivek Yadav (CFO), all IIT "
     "Ropar graduates. Shubhendra and Ashish launched the first product in November 2023; Adarsh and "
     "Vivek joined in February 2024."),
    ("Is this the same person as other people named Shubhendra Gautam?",
     "No. This site is about the founder of TRADO who studied at IIT Ropar. He is not connected with "
     "The Abhyas, and he is not the software engineer of the same name who studied at IIIT Allahabad."),
]

HUFFPOST = "https://www.huffingtonpost.in/entry/punjab-s-young-tech-founders-take-on-everything-from-fastag-to-army-weapons_in_5df0d521e4b06a50a2e79823"

# (when, what, optional source label, optional source url)
TIMELINE = [
    ("2014, 2016", "Class X and XII at DALIMSS Sunbeam School, Varanasi"),
    ("Jul 2017", "Joined IIT Ropar, B.Tech in Electrical Engineering; joined the Robotics Club"),
    ("Nov 2017 - Feb 2018", "Designed a 50 kg wireless fighter robot (750 x 750 x 1000 mm)"),
    ("Jan - Apr 2018", "Built the Technology Museum Lab website in a team of three"),
    ("Mar 2018", "Volunteer at BAJA SAEINDIA, managing the manoeuvrability test"),
    ("Jun - Nov 2018", "Research intern, PunjRobotics: real-time motion capture and control for a wearable upper-limb exoskeleton"),
    ("Aug 2018", "Started the Smart Talking Mirror: voice, touch and gesture control, augmented-reality try-on, home automation"),
    ("Aug 2018 - May 2019", "Co-Representative, Aeromodelling Club, IIT Ropar"),
    ("Oct - Dec 2018", "Autonomous drone to carry medical kits in storms, for the Inter IIT Tech Meet"),
    ("Nov 2018 - Jan 2019", "Deployable-wing design, selected for a DRDO exhibition; autonomous RC plane to carry blood to remote areas"),
    ("Jan 2019", "Mirror startup incubated at the Technology Business Incubator Foundation (TBIF), IIT Ropar; grand finale of the Startup India Punjab Yatra, selected out of 210 companies"),
    ("Feb 2019", "2nd place, Makeathon, and 3rd place, Project Sushen, at Advitiya 2019"),
    ("Apr 2019 - May 2020", "Easy Krishi: an app for farmers to hire tractors, labour and equipment at government-fixed prices"),
    ("May 2019 - May 2021", "Representative, Robotics Club; student coordinator at Pehchaan, teaching robotics to government school students"),
    ("Jul 2019", "Zynix Technoking Pvt Ltd registered, an AI and mixed-reality (AR/VR) startup"),
    ("Aug 2019 - Feb 2020", "Core team, Event Head and Startup Conclave Head, Advitiya 2020; built the festival's registration and payments website"),
    ("Oct - Dec 2019", "Autonomous terrace-farming robot for hilly areas; DRDO SASE UAV Fleet Challenge (drone swarm with computer vision); IoT water monitoring and home automation"),
    ("Dec 2019", "Contingent Leader, Inter IIT Tech Meet, IIT Roorkee"),
    ("Dec 2019", "Featured by HuffPost India at the Progressive Punjab Investors Meet", "HuffPost India", HUFFPOST),
    ("2019 - 2020", "Sweepy: beacon-based indoor tracking for housekeeping, accurate to about one square foot; prototyped and tested, then shelved when COVID-19 arrived"),
    ("Mar - Jul 2020", "Designed and tested a low-cost ventilator during the first COVID-19 wave"),
    ("Jul 2020", "Top 20 in round 1, Flipkart GRiD 2.0 engineering campus challenge"),
    ("Jan 2021", "Delegate, HPAIR Harvard Conference 2021"),
    ("2021", "Graduated from IIT Ropar"),
    ("2021 - 2022", "Built Shuzzly, a virtual shoe try-on with automatic size recommendation"),
    ("2022", "Began studying markets and derivatives; built indicators and algos for the trading community"),
    ("Dec 2022", "First algo product, tested on MetaTrader 5, failed at launch because of slippage on third-party platforms; decided to build an own platform"),
    ("Nov 2023", "Launched the TRADO scalping terminal with Ashish Bedi on one broker; 0 to 500+ users in under two months", "trado.trade", "https://www.trado.trade/our-story"),
    ("Feb 2024", "Pre-incubation at IIT Gandhinagar; Adarsh Kumar and Vivek Yadav joined as co-founders"),
    ("2024", "Startup India recognition; terminal connected to eight Indian brokers; exhibited at Global Fintech Fest, Mumbai", "trado.trade", "https://www.trado.trade/our-story"),
    ("Sep 2024", "Windigotrade Pvt Ltd incorporated"),
    ("Dec 2024", "100X.VC invested in TRADO's pre-seed round"),
    ("Jan 2025", "TRADO announced in 100X.VC's twelfth cohort", "Inc42", "https://inc42.com/company/trado-backed-by-100x-vc-/"),
    ("2025", "Launched copy trading, algo trading and the trading journal"),
    ("2025", "Invited back to IIT Ropar for Corporate Connect 3.0, an industry connect hosted by the Department of Electrical Engineering, alongside NXP Semiconductors, Mahindra and MathWorks"),
    ("2025", "First podcast appearance, hosted by Zubair Ahmed of Brown Men Marketing"),
    ("2025 - 2026", "TRADO x WazirX futures automation; Connect by TRADO live as an official partner of CoinDCX", "Connect by TRADO", "https://connect.trado.trade/about"),
    ("Mar 2026", "Invited as speaker and judge at Niti Yukt, the Indian Startup Case Summit 2026, at NALSAR University of Law, Hyderabad, where TRADO was Analytics Track Partner"),
]

STORY = """
## It started with a 50-kilo fighter robot

I grew up in Varanasi and went to DALIMSS Sunbeam School. In 2017 I joined IIT Ropar to study electrical engineering. I walked into the Robotics Club in my first month and, in a sense, never left.

My first real build came that winter. For the institute's robo-war event we designed a wireless fighter robot: 750 mm wide, a metre tall, 50 kilograms, armed, and built in the mechanical workshop from AutoCAD drawings. It taught me motors, controllers and the difference between a design that works on paper and one that survives a collision. In the same months I helped build a website for the institute's technology museum lab and volunteered at BAJA SAEINDIA, running the manoeuvrability test.

## A summer inside an exoskeleton

In the summer of 2018 I joined PunjRobotics at IIT Ropar as a research intern, on a wearable exoskeleton for the upper limb. My job was to capture the motion of a human arm in real time. I combined inertial sensors with a Kinect depth camera to get live 3D coordinates of the limb, then used a National Instruments CompactRIO controller to simulate and drive the motion.

It was my first taste of a system where timing is everything.

> A few milliseconds of lag is the difference between a machine that helps and one that hurts.

That idea followed me for years.

## Things that fly

That autumn I became Co-Representative of the Aeromodelling Club, and for a year most of what I built had wings or rotors.

- **A medical-kit drone** for the Inter IIT Tech Meet in December 2018. It flew a planned route in bad weather with a 50-gram payload, watched its own battery and turned back if it could not complete the trip.
- **A radio-controlled plane with a cambered airfoil wing**, made fully autonomous with an ArduPilot flight controller and GPS. The goal was to carry blood to remote areas with no pilot.
- **Deployable wings.** We studied and simulated mechanisms that let a wing unfold in flight without turbulence. The design was selected for a DRDO exhibition.
- **Navigation maths.** I modelled how an extended Kalman filter can correct a drone's latitude, longitude and height using a gyrocompass and a depth sensor.
- **A drone swarm** for the DRDO SASE UAV Fleet Challenge in late 2019. The fleet flew autonomously, planned its own visual coverage and picked targets out of clutter with computer vision. We used YOLOv3 and ResNet for detection and MAVLink for communication between drones.

## Robots for real problems

Back on the ground, the Robotics Club gave me harder problems each year.

- **A toilet-cleaning robot** for an Inter IIT Tech Meet. In a team of six, two of us built the computer vision. With a Kinect and a Raspberry Pi the robot found stains, a bucket and paper on the floor of a room it had never seen, and navigated to them.
- **A traffic signal that watches the road.** A camera and a Raspberry Pi measured traffic density with OpenCV and set the signal timing to match.
- **A terrace-farming robot** for hilly regions, built for the Inter IIT Tech Meet in December 2019. It ploughed, seeded, levelled and harvested, and had a lifting mechanism to climb from one terrace to the next. It found its position by reading the texture of the soil with visual odometry.
- **Easy Krishi**, an Android app that began as a course project on what farmers actually need. It let a farmer book a tractor, labour or equipment at government-fixed prices and check live market rates for seeds.
- **Low-cost home automation and water monitoring**, using Bolt IoT, LoRa boards and voice control.
- **A low-cost ventilator**, designed and tested in the first months of COVID-19 in 2020 with a PLC and stepper motors.

Not all of these became products. Each one taught me to take a vague problem, break it into sensors, software and control, and get to a working prototype quickly.

## A mirror that talks back, and my first company

The project that changed my direction started in August 2018 with a simple wish: I wanted a mirror you could talk to.

The Smart Talking Mirror showed your reflection with useful information layered on top. You controlled it by voice, touch or gesture. It worked as a personal assistant, ran the home's appliances, and used augmented reality so you could try a hairstyle or an outfit without changing. We were also working on tracking fitness and appearance over time. The first version ran on a Raspberry Pi; later ones used an ASUS Tinker Board, a Kinect sensor and Google's AIY voice kit.

In January 2019 the idea was incubated at the Technology Business Incubator Foundation at IIT Ropar, and it reached the grand finale of the Startup India Punjab Yatra, selected out of 210 companies. That February our teams placed second in the Makeathon and third in Project Sushen at Advitiya, the institute's tech festival. In July 2019 we registered the company as Zynix Technoking Pvt Ltd, to put smart mirrors into homes, salons, hotels, cars and shops. That December, at the Progressive Punjab Investors Meet, [HuffPost India featured the mirror](%s) in a story on Punjab's young technology founders.

I was a second-year student running a company and its technology. I learned what no course covers: registering a company, pitching to people who have heard a hundred pitches, and finding out that a good demo is not yet a business.

## Sweepy: tracking a clean floor, tile by tile

Alongside Zynix I started a second venture with a senior from IIT Ropar, Avinash Gupta. Sweepy was a housekeeping management service built on indoor positioning. We used Bluetooth beacons to track a cleaner's position to within about one square foot, so a building manager could see which tiles had been cleaned without a supervisor walking the floor.

We built the prototype and tested it. It worked, but the hardware cost too much to deploy at scale and we could not raise funding for it. We dropped it when COVID-19 arrived.

## Shuzzly: trying on shoes without a shop

After graduating in 2021 I took the mirror's best idea, virtual try-on, and narrowed it to one product. Shuzzly let you try on shoes virtually and recommended your size automatically. I trained the machine-learning models behind the fit and sizing myself, and finished a working prototype as an Android app.

I hoped to work with brands like Nike and Adidas. Those collaborations did not happen, and I dropped the idea. By then I had built three products that worked and none that had become a business. The lesson was the same each time.

> Technology that works is the start of a company, not the whole of it.

## Leading, not only building

Alongside the projects I took on roles that had little to do with soldering. After the Aeromodelling Club I became Representative of the Robotics Club, and held the role from 2019 to 2021. I led IIT Ropar's contingent at the Inter IIT Tech Meet at IIT Roorkee in December 2019. For Advitiya 2020 I was on the core team as Event Head, ran the Startup Conclave, and built the festival's registration and payments website in Django.

I coordinated Pehchaan, a student initiative where we taught robotics to children from government schools. I reached the top 20 in the first round of Flipkart GRiD 2.0 in 2020, and in January 2021 I was a delegate at the HPAIR Harvard Conference.

These roles taught me to get a group of talented, stubborn people to ship one thing together. That turned out to be most of what a founder does.

## A war, a curious engineer and a thousand traders

In 2022, as the Russia-Ukraine war shook markets, I invested some of my own capital and became curious about how finance actually works. I started with the basics of the stock market, then moved to derivatives, the Indian market and global markets.

I did not learn alone. Over the next years I got to know and talk with more than a thousand experienced traders, and they kept describing the same gap between technology and trading. Advanced tools for Indian retail traders were missing, too expensive, or too complicated for ordinary people. Traders knew their strategies but had no simple way to automate them. Even a basic scalping terminal for derivatives did not exist.

So I started building. I wrote trading indicators and algos and gave them to the community. As traders used them, I gained the confidence to do something bigger for them. I built my own algo product, tested it on MetaTrader 5, and planned to launch it through a third-party platform in December 2022.

> On launch day, it failed.

The strategy was not the problem. The slippage on the third-party platforms that executed the orders was. That day I decided to build my own algo platform: one where a trader can describe a strategy in a plain prompt, backtest it and automate it. I kept writing algos for the community while I researched how to build it.

It was a familiar kind of problem. A drone that must decide in milliseconds whether to continue or turn back is not so different from software that must place an order the instant a signal fires. Both are real-time systems where delay costs something. I knew how to build those.

## Zero to 500 users in two months

In November 2023 Ashish Bedi and I launched the first version of TRADO: a scalping terminal for derivatives traders, connected to one broker, Finvasia. The response surprised us. In under two months it went from zero to more than 500 users.

In February 2024 we moved to IIT Gandhinagar for a six-month pre-incubation. Two more friends from IIT Ropar, Adarsh Kumar and Vivek Yadav, joined us there, and a senior from our college backed us with an angel round. We kept adding brokers until the terminal worked with eight, and added no-code algos and risk tools.

In the autumn of 2024 we incorporated the company as Windigotrade Pvt Ltd, and in October we met 100X.VC. They invested in our pre-seed round that December, and TRADO was announced in their twelfth cohort in January 2025. We are also recognised under Startup India.

By late 2024 more than 1,500 traders had placed over 800,000 orders on the terminal. It has since passed 10,000 sign-ups and 2 million orders. Copy trading, algo trading, custom indicators and a trading journal followed through 2025.

## The move to crypto

Today our main product is [Connect by TRADO](https://connect.trado.trade). It is a no-code, low-latency algo trading platform: a trader can automate their own strategy, run one from the algo marketplace or create their own copy trading group, and every order is placed in the trader's own exchange account. WazirX traders get the same platform at wazirx.trado.trade. We are an official automation and API trading partner of CoinDCX and WazirX, both FIU-registered exchanges. More than 2,600 traders are active on it, with over Rs 191 crore of CoinDCX futures volume a month. Our newest product is Strategy Lab at algo.trado.trade: an AI-powered, no-code platform where a trader can create a strategy, backtest it on historical data and automate it for the crypto futures market.

One thing has stayed constant. TRADO is a technology company. We are not a broker, an exchange or a custodian, and we never hold a trader's funds.

## Back on campus, on the other side of the room

In 2025 IIT Ropar invited me back. The Department of Electrical Engineering was hosting Corporate Connect 3.0, its industry connect, and TRADO was in the room with NXP Semiconductors, Mahindra and MathWorks. A few years earlier I had been a student in those same labs, building robots between classes. Walking in as a founder, and meeting the professors who taught me, was one of the proudest days I have had.

In March 2026 I was invited to NALSAR University of Law in Hyderabad as a speaker and judge at Niti Yukt, the Indian Startup Case Summit. TRADO was the Analytics Track Partner, so we gave students a real problem from our own business: how should TRADO grow? More than 350 teams registered, and nine finalists presented their answers to me in person.

> I went to judge. I came back with a page of notes.

Students ask the questions that founders stop asking, and I plan to keep going back.

## What I believe now

Retail traders in India are told two stories: that trading is gambling, and that someone has a secret strategy to sell them. I think both are wrong. Trading is a discipline of rules, sizing and risk, and software can make that discipline easier to follow.

I still build the way I did at Ropar: start with a problem someone actually has, get a prototype in front of them fast, and let the result decide.
""" % HUFFPOST

PRODUCTS = [
    ("Connect by TRADO", "TradingView alert automation, marketplace strategies and copy trading on CoinDCX", "connect.trado.trade", "https://connect.trado.trade"),
    ("TRADO Terminal", "Execution terminal for Indian derivatives traders, launched November 2023", "trado.trade", "https://www.trado.trade"),
    ("Strategy Lab", "Build and backtest systematic strategies", "algo.trado.trade", "https://algo.trado.trade"),
    ("TRADO x WazirX", "Futures automation for WazirX users", "wazirx.trado.trade", "https://wazirx.trado.trade"),
]

UPCOMING = [
    ("What does \"crypto\" mean to you?", "Five kinds of crypto trader and what each needs."),
    ("Investing is not safe and trading is not gambling", "How risk actually works."),
    ("Crypto spot vs futures in India", "How the two differ, including how each is taxed."),
]


# ---------------------------------------------------------------- layout

PORTRAIT = "/assets/shubhendra-gautam-portrait.jpg"
SQUARE = "/assets/shubhendra-gautam-founder-ceo-trado.jpg"
TRADO_LOGO = "/assets/trado-logo-white.svg"
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800'
    '&family=JetBrains+Mono:wght@400;500;600&display=swap">'
)


def page(path, title, description, body, schema=None, noindex=False, crumb=None):
    graph = list(schema or [])
    if crumb:
        graph.append(breadcrumb(crumb, path))
    ld = ""
    if graph:
        data = {"@context": "https://schema.org", "@graph": graph}
        ld = '<script type="application/ld+json">' + json.dumps(data, indent=1) + "</script>"
    nav = "".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == path else ""}>{label}</a>'
        for label, href in NAV
    )
    profiles = "".join(f'<a href="{u}" rel="me noopener">{n}</a>' for n, u in PROFILES)
    robots = '<meta name="robots" content="noindex">' if noindex else ""
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#05060c">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{DOMAIN}{path}">
{robots}
<meta property="og:type" content="{'profile' if path == '/' else 'website'}">
<meta property="og:site_name" content="Shubhendra Gautam">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{DOMAIN}{path}">
<meta property="og:image" content="{DOMAIN}{SQUARE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="1200">
<meta property="og:image:alt" content="Shubhendra Gautam, Founder and CEO of TRADO">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@Shubhendra_07">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon-192.png" type="image/png" sizes="192x192">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
{FONTS}
<link rel="stylesheet" href="/style.css?v={TODAY}j">
{ld}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site"><div class="inner">
  <a class="brand" href="/"><span class="mark" aria-hidden="true">SG</span>Shubhendra Gautam</a>
  <nav aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site"><div class="inner">
  <div class="row">
    <nav aria-label="Profiles">{profiles}</nav>
    <a class="built" href="https://www.trado.trade" rel="noopener">Founder of <img src="{TRADO_LOGO}" alt="TRADO" width="93" height="22"></a>
  </div>
  <p>{FOOTER_LINE}</p>
  <p class="fine">&copy; 2026 Shubhendra Gautam &middot; Last updated {TODAY}</p>
</div></footer>
</body>
</html>
"""
    target = OUT / path.strip("/") / "index.html" if path != "/" else OUT / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(doc, encoding="utf-8")


def head(eyebrow, h1, lede, extra=""):
    return f"""<header class="page-head">
  <p class="eyebrow">{eyebrow}</p>
  <h1>{h1}</h1>
  <p class="lede">{lede}</p>{extra}
</header>"""


CTA = f"""
<section class="cta panel">
  <div>
    <h2>Building something in trading or fintech?</h2>
    <p>I'm always up for a conversation with founders, traders, journalists and podcast hosts.</p>
  </div>
  <p class="actions"><a class="button" href="/contact/">Get in touch</a><a class="button ghost arrow" href="https://www.linkedin.com/in/shubhendragautam/" rel="me noopener">LinkedIn </a></p>
</section>
"""

# (year, tag, css class, line)
LOG = [
    ("2017", "BOOT", "t-boot", "IIT Ropar. Electrical engineering by day, Robotics Club by night."),
    ("2019", "BUILD", "t-build", "A mirror you can talk to. First company. A feature in HuffPost India."),
    ("2022", "FAIL", "t-fail", "First trading product breaks on launch day. Lesson logged."),
    ("2023", "SHIP", "t-ship", "TRADO terminal goes live. Zero to 500 users in two months."),
    ("2025", "FUND", "t-fund", "100X.VC backs TRADO in its twelfth cohort."),
    ("2026", "LIVE", "t-live", "Connect by TRADO for CoinDCX and TRADO x WazirX for WazirX, as an official partner of both."),
]

PRODUCT_COPY = {
    "Connect by TRADO": ("Crypto futures automation", "No-code algo trading with low latency. Automate your own strategy, pick one from the algo marketplace or set up your own copy trading group, and it runs in your own CoinDCX account."),
    "TRADO Terminal": ("Where it began", "For the Indian derivatives market: the scalping terminal we launched in November 2023 because existing ones were too slow for options. It grew to eight Indian brokers."),
    "Strategy Lab": ("AI strategy platform", "An AI-powered, no-code algo trading platform for crypto futures. Create a strategy, backtest it on years of market history, then automate it."),
    "TRADO x WazirX": ("Partnership", "TRADO is an official automation and API trading partner of WazirX. The same no-code, low-latency algo trading platform, built for futures traders on WazirX."),
}


# ---------------------------------------------------------------- pages

def build():
    OUT.mkdir(exist_ok=True)

    # Home
    log = "".join(
        f'<li><time>{y}</time><b class="{c}">{t}</b><span>{html.escape(line)}</span></li>' for y, t, c, line in LOG)
    body = f"""
<section class="hero">
  <div>
    <p class="eyebrow">Founder &amp; CEO, TRADO &nbsp;/&nbsp; IIT Ropar</p>
    <h1><span>Shubhendra</span><span class="grad">Gautam</span></h1>
    <p class="tagline">I build software that turns a trading idea into a live order, before the moment passes.</p>
    <p class="intro">I spent college building robots that fight, drones that fly themselves and a mirror you could talk to. Then my first trading product failed on launch day, and I found the problem I wanted to spend years on. Today I run TRADO, where thousands of traders automate their strategies.</p>
    <p class="actions"><a class="button" href="/journey/">Read the full story</a><a class="button ghost" href="/trado/">See what I'm building</a></p>
    <a class="role" href="https://www.trado.trade" rel="noopener">Founder of <img src="{TRADO_LOGO}" alt="TRADO" width="110" height="26"></a>
  </div>
  <figure class="portrait-card" style="margin:0">
    <img class="portrait" src="{PORTRAIT}" width="960" height="1200" alt="Shubhendra Gautam, Founder and CEO of TRADO, arms crossed, wearing a TRADO t-shirt">
    <figcaption class="chip"><span class="live">Building TRADO</span></figcaption>
  </figure>
</section>

<section aria-label="TRADO in numbers">
  <dl class="stats">
    <div><dt>2M+</dt><dd>orders placed through TRADO Terminal</dd></div>
    <div><dt>10,000+</dt><dd>traders signed up on the terminal</dd></div>
    <div><dt>2,600+</dt><dd>active traders on Connect by TRADO</dd></div>
    <div><dt>&#8377;191 Cr+</dt><dd>monthly CoinDCX futures volume through Connect</dd></div>
  </dl>
</section>

<section class="block">
  <div class="head">
    <div><p class="eyebrow">The journey</p><h2>Nine years, in six lines</h2></div>
    <p>Every founder story looks tidy from far away. Mine has a red line in the middle, and it is the one that matters most.</p>
  </div>
  <div class="log panel">
    <div class="bar"><span>journey / execution log</span><span class="live">Live</span></div>
    <ol>{log}</ol>
  </div>
  <p class="actions"><a class="button ghost" href="/journey/#timeline">See the full timeline</a></p>
</section>

<section class="block">
  <div class="head">
    <div><p class="eyebrow">The short version</p><h2>Three acts</h2></div>
  </div>
  <div class="grid3">
    <article class="card panel">
      <span class="num">01 / 2017 - 2021</span>
      <h3>Robots first</h3>
      <p>A 50-kilo fighter robot. A drone that carries medical kits through storms. An exoskeleton that reads your arm in real time. IIT Ropar taught me that in real-time systems, a few milliseconds decide everything.</p>
      <a class="more" href="/journey/#it-started-with-a-50-kilo-fighter-robot">How it started</a>
    </article>
    <article class="card panel">
      <span class="num">02 / 2019 - 2022</span>
      <h3>Three products. Zero businesses.</h3>
      <p>A talking mirror, an indoor tracker accurate to one square foot, and a virtual shoe try-on. All three worked. None became a company. That was the expensive part of my education.</p>
      <a class="more" href="/journey/#a-mirror-that-talks-back-and-my-first-company">What went wrong</a>
    </article>
    <article class="card panel">
      <span class="num">03 / 2022 - now</span>
      <h3>Then, the right problem</h3>
      <p>A thousand traders told me the same thing: they knew their strategy, but had no simple way to automate it. So we built TRADO, and went from zero to 500 users in two months.</p>
      <a class="more" href="/journey/#zero-to-500-users-in-two-months">How TRADO began</a>
    </article>
  </div>
</section>

<blockquote class="quote panel">
  <p>Technology that works is the start of a company, not the whole of it.</p>
  <cite>What three failed products taught me</cite>
</blockquote>

<section class="block">
  <div class="head">
    <div><p class="eyebrow">Now building</p><h2>A signal fires. The order is placed.</h2></div>
    <p>TRADO is a technology platform. Orders go into the trader's own account. We are not a broker, an exchange or a custodian.</p>
  </div>
  <div class="grid2">
    <article class="card panel">
      <span class="tag">Crypto futures automation</span>
      <h3>Connect by TRADO</h3>
      <p>No-code algo trading with low latency. Automate your own strategy, pick one from the algo marketplace or set up your own copy trading group, and it runs in your own CoinDCX account.</p>
      <a class="more arrow" href="https://connect.trado.trade" rel="noopener">connect.trado.trade </a>
    </article>
    <article class="card panel">
      <span class="tag">AI strategy platform</span>
      <h3>Strategy Lab</h3>
      <p>An AI-powered, no-code algo trading platform for crypto futures. Create a strategy, backtest it on years of market history, then automate it.</p>
      <a class="more arrow" href="https://algo.trado.trade" rel="noopener">algo.trado.trade </a>
    </article>
  </div>
</section>

<section class="block">
  <div class="head"><div><p class="eyebrow">Backed by and featured in</p><h2>Who has taken notice</h2></div></div>
  <ul class="chips">
    <li><span class="chip-item">100X.VC <small>Cohort 12</small></span></li>
    <li><span class="chip-item">CoinDCX <small>Official partner</small></span></li>
    <li><span class="chip-item">WazirX <small>Partner</small></span></li>
    <li><span class="chip-item">Startup India <small>Recognised</small></span></li>
    <li><span class="chip-item">IIT Gandhinagar <small>Research Park</small></span></li>
    <li><a class="chip-item" href="{HUFFPOST}" rel="noopener">HuffPost India <small>2019 feature</small></a></li>
    <li><a class="chip-item" href="https://inc42.com/company/trado-backed-by-100x-vc-/" rel="noopener">Inc42 <small>2025 mention</small></a></li>
  </ul>
</section>
{CTA}
"""
    page("/", "Shubhendra Gautam | Founder & CEO of TRADO",
         "Official site of Shubhendra Gautam, IIT Ropar alumnus and Founder & CEO of TRADO, an algo trading and AI automation platform for the Indian and crypto derivatives markets.",
         body,
         schema=[{"@type": "ProfilePage", "@id": f"{DOMAIN}/#profilepage", "url": f"{DOMAIN}/",
                  "name": "Shubhendra Gautam | Founder & CEO of TRADO", "inLanguage": "en",
                  "dateModified": TODAY, "mainEntity": PERSON},
                 {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/",
                  "name": "Shubhendra Gautam", "alternateName": ["shubhendragautam.com", "Shubhendra Gautam, Founder of TRADO"],
                  "publisher": {"@id": f"{DOMAIN}/#person"}}])

    # About
    facts = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in FACTS)
    faq = "".join(f"<details><summary>{html.escape(q)}</summary><p>{html.escape(a)}</p></details>" for q, a in FAQ)
    body = f"""
{head("About", "About Shubhendra Gautam",
      "Engineer first, founder second. For nine years I have built things that must work in real time: robots, drones, and now trading systems.")}
<article class="prose">
  <aside class="facts panel"><h2>Quick facts</h2><dl>{facts}</dl></aside>
  {md(BIO_150)}
  {md(BIO_400)}
  <h2 id="questions">Questions people ask</h2>
  <div class="faq">{faq}</div>
</article>
{CTA}
"""
    page("/about/", "About Shubhendra Gautam | Biography",
         "Biography of Shubhendra Gautam: electrical engineer from IIT Ropar, co-founder of Zynix Technoking, and Founder & CEO of TRADO.",
         body, crumb="About",
         schema=[{"@type": "AboutPage", "url": f"{DOMAIN}/about/", "about": {"@id": f"{DOMAIN}/#person"}},
                 {"@type": "FAQPage", "mainEntity": [
                     {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
                     for q, a in FAQ]}])

    # Journey
    rows = []
    for item in TIMELINE:
        when, what = item[0], html.escape(item[1], quote=False)
        src = f' <a class="src" href="{item[3]}">{item[2]}</a>' if len(item) > 2 else ""
        rows.append(f"<li><time>{when}</time><p>{what}{src}</p></li>")
    body = f"""
{head("The journey", 'From fighter robots to <span class="grad">trading engines</span>',
      "My first trading product failed on launch day. This is the story of everything that came before it, and the company that came after.",
      '<nav class="toc" aria-label="On this page"><a href="#timeline">Skip to the dated timeline</a></nav>')}
<article class="prose story">
  {md(STORY)}
</article>
<section class="block" id="timeline">
  <div class="head"><div><p class="eyebrow">Every step, dated</p><h2>Timeline</h2></div>
  <p>{len(TIMELINE)} entries, from school in Varanasi to today. Sources are linked where they exist.</p></div>
  <ol class="timeline">{''.join(rows)}</ol>
</section>
{CTA}
"""
    page("/journey/", "Journey | Shubhendra Gautam",
         "From robotics at IIT Ropar to trading systems: the story and a dated timeline of Shubhendra Gautam's work, with sources.",
         body, crumb="Journey",
         schema=[{"@type": "Article", "headline": "From fighter robots to trading engines",
                  "author": {"@id": f"{DOMAIN}/#person"}, "publisher": {"@id": f"{DOMAIN}/#person"},
                  "image": f"{DOMAIN}{SQUARE}",
                  "datePublished": "2026-12-20", "dateModified": TODAY,
                  "mainEntityOfPage": f"{DOMAIN}/journey/"}])

    # TRADO
    pcards = "".join(
        f'<article class="card panel"><span class="tag">{PRODUCT_COPY[n][0]}</span><h3>{n}</h3>'
        f'<p>{PRODUCT_COPY[n][1]}</p><a class="more arrow" href="{u}" rel="noopener">{l} </a></article>'
        for n, d, l, u in PRODUCTS)
    team = [("SG", "Shubhendra Gautam", "Founder &amp; CEO"), ("AK", "Adarsh Kumar", "Co-founder &amp; CTO"),
            ("AB", "Ashish Bedi", "Co-founder &amp; COO"), ("VY", "Vivek Yadav", "Co-founder &amp; CFO")]
    tcards = "".join(
        f'<li class="panel"><span class="av" aria-hidden="true">{i}</span><strong>{n}</strong><span>{r}</span></li>'
        for i, n, r in team)
    body = f"""
<header class="page-head">
  <img class="logo-lockup" src="{TRADO_LOGO}" alt="TRADO" width="195" height="46">
  <h1>A signal fires. <span class="grad">The order is placed.</span></h1>
  <p class="lede">Most traders know their strategy. What they lack is a way to run it without sitting at a screen all day. TRADO is the software that closes that gap.</p>
</header>
<article class="prose">
  <p>I started TRADO in 2023. Ashish Bedi launched the first terminal with me that November, and Adarsh Kumar and Vivek Yadav joined as co-founders in February 2024. All four of us studied at IIT Ropar. The company is operated by Windigotrade Pvt Ltd from the Research Park at IIT Gandhinagar.</p>
  <p><strong>One thing we are careful about:</strong> TRADO is a technology provider. Orders are placed in the trader's own exchange or broker account. We are not a broker, an exchange or a custodian, and we never hold customer funds.</p>
</article>
<section class="block">
  <div class="head"><div><p class="eyebrow">Products</p><h2>What we build</h2></div></div>
  <div class="grid2">{pcards}</div>
</section>
<section class="block">
  <div class="head"><div><p class="eyebrow">Founding team</p><h2>Four batchmates from IIT Ropar</h2></div></div>
  <ul class="team">{tcards}</ul>
</section>
<section class="block">
  <div class="head"><div><p class="eyebrow">Backing and recognition</p><h2>Who stands behind us</h2></div></div>
  <ul class="chips">
    <li><span class="chip-item">100X.VC <small>Cohort 12, January 2025</small></span></li>
    <li><span class="chip-item">CoinDCX <small>Official partner</small></span></li>
    <li><span class="chip-item">WazirX <small>Partner</small></span></li>
    <li><span class="chip-item">Startup India <small>Recognised</small></span></li>
    <li><span class="chip-item">IIT Gandhinagar <small>Research Park</small></span></li>
  </ul>
</section>
<article class="prose">
  <h2>My role</h2>
  <p>As CEO I set the product direction, build partnerships with exchanges and brokers, and lead fundraising. I still spend a good part of every week talking to traders, because that is where every product we have shipped began.</p>
  <p class="note">Trading involves risk. TRADO provides software, not investment advice, and does not guarantee returns.</p>
</article>
{CTA}
"""
    page("/trado/", "TRADO | Founded by Shubhendra Gautam",
         "What TRADO is, what it builds and who founded it. TRADO is a trading technology platform, not a broker.",
         body, crumb="TRADO",
         schema=[{"@type": "Organization", "@id": "https://www.trado.trade/#org", "name": "TRADO",
                  "legalName": "Windigotrade Pvt Ltd", "url": "https://www.trado.trade",
                  "founder": {"@id": f"{DOMAIN}/#person"}}])

    # Writing
    ups = "".join(
        f'<li class="panel"><span class="soon">Coming soon</span><strong>{html.escape(t)}</strong><span>{html.escape(d)}</span></li>'
        for t, d in UPCOMING)
    body = f"""
{head("Writing", "Notes from the build",
      "What I am learning about trading systems, crypto markets in India and building a company. No tips, no signals, no investment advice.")}
<section class="block" style="padding-top:28px">
  <ul class="posts">
    <li class="panel"><a href="/journey/"><strong>From fighter robots to trading engines</strong></a><span>The origin story: robots, drones, three products that never became businesses, and the one that did.</span></li>
    {ups}
  </ul>
  <p style="margin-top:22px;color:var(--muted)">Shorter posts appear first on <a href="https://www.linkedin.com/in/shubhendragautam/" rel="me noopener">LinkedIn</a>.</p>
</section>
"""
    page("/writing/", "Writing | Shubhendra Gautam",
         "Articles by Shubhendra Gautam on algorithmic trading, crypto market structure and building a fintech startup in India.",
         body, crumb="Writing")

    # Press
    body = f"""
{head("Press and media", "For journalists and hosts",
      "Bios you can copy, coverage so far, and topics I can speak on. Use any of it with credit.")}
<article class="prose">
  <h2>Bios</h2>
  <h3>One line</h3>
  <blockquote>{html.escape(BIO_ONE)}</blockquote>
  <h3>About 50 words</h3>
  <blockquote>{html.escape(BIO_50)}</blockquote>
  <h3>About 150 words</h3>
  <blockquote>{md(BIO_150)}</blockquote>
  <h2>Coverage</h2>
  <ul>
    <li><a href="{HUFFPOST}">Punjab's Young Tech Founders Take On Everything From FASTag To Army Weapons</a>, HuffPost India, 11 December 2019</li>
    <li><a href="https://inc42.com/company/trado-backed-by-100x-vc-/">Meet The 18 Startups Backed By 100X.VC In Its 12th Cohort</a>, Inc42, 18 January 2025 (company mention)</li>
  </ul>
  <h2>Topics I can speak on</h2>
  <ul>
    <li>How retail trading automation actually works</li>
    <li>Execution speed, and why slippage kills good strategies</li>
    <li>Indian crypto tax for traders</li>
    <li>Using AI in strategy research</li>
    <li>Building a startup from an IIT incubator, and the products that failed first</li>
  </ul>
  <h2>Talks, judging and appearances</h2>
  <ul>
    <li>Speaker and judge, Niti Yukt: The Indian Startup Case Summit 2026, NALSAR University of Law, Hyderabad</li>
    <li>Corporate Connect 3.0, Department of Electrical Engineering, IIT Ropar, 2025</li>
    <li>Podcast guest, Brown Men Marketing, hosted by Zubair Ahmed, 2025</li>
    <li>Global Fintech Fest 2024</li>
  </ul>
  <h2>Photograph</h2>
  <p><a href="{SQUARE}">Portrait of Shubhendra Gautam</a> (JPG, 1200 x 1200). Free to use with stories about Shubhendra or TRADO.</p>
  <h2>Media contact</h2>
  <p>Write to <a href="mailto:{CONTACT_EMAIL}">{CONTACT_EMAIL}</a>.</p>
</article>
"""
    page("/press/", "Press and media | Shubhendra Gautam",
         "Media coverage, bios, photographs and contact details for journalists and event organisers.",
         body, crumb="Press")

    # Gallery (kept out of the nav, the sitemap and search until more photographs are approved)
    albums, images = "", []
    for album in GALLERY:
        title, when, about, shots = album[:4]
        wide = len(album) > 4
        dims = 'width="1600" height="900"' if wide else 'width="933" height="1400"'
        cells = ""
        for shot in shots:
            fname, alt = shot[:2]
            tall = ' class="tall"' if len(shot) > 2 else ""
            src = f"/assets/gallery/{fname}"
            cells += f'<a href="{src}"{tall}><img src="{src}" alt="{html.escape(alt)}" loading="lazy" {dims}></a>'
            images.append({"@type": "ImageObject", "contentUrl": DOMAIN + src, "caption": alt,
                           "creditText": "Shubhendra Gautam"})
        albums += f"""
<section class="block album">
  <div class="head"><div><p class="eyebrow">{html.escape(when)}</p><h2>{html.escape(title)}</h2></div>
  <p>{html.escape(about)}</p></div>
  <div class="shots{' wide' if wide else ''}">{cells}</div>
</section>"""
    body = head("Photos", 'Moments from the <span class="grad">journey</span>',
                "Portraits, talks, campus visits and events. Click any photo to open it full size.") + albums + CTA
    page("/gallery/", "Photos | Shubhendra Gautam",
         "Official photographs of Shubhendra Gautam, Founder & CEO of TRADO: portraits, talks and events.",
         body, crumb="Photos",
         schema=[{"@type": "ImageGallery", "url": f"{DOMAIN}/gallery/", "name": "Photos of Shubhendra Gautam",
                  "about": {"@id": f"{DOMAIN}/#person"}, "image": images}])

    # Videos (built only when the VIDEOS list has entries)
    if VIDEOS:
        cards = "".join(f"""
    <article class="card panel video">
      <div class="frame"><iframe src="https://www.youtube-nocookie.com/embed/{vid}" title="{html.escape(t)}"
        loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
      <span class="tag">{html.escape(when)}</span><h3>{html.escape(t)}</h3><p>{html.escape(d)}</p>
    </article>""" for t, when, d, vid in VIDEOS)
        body = head("Videos", "Talks, podcasts and explainers",
                    "Conversations about trading systems, crypto markets and building a company.") + \
            f'<section class="block" style="padding-top:28px"><div class="grid2">{cards}</div></section>' + CTA
        page("/videos/", "Videos | Shubhendra Gautam",
             "Talks, podcasts and explainers featuring Shubhendra Gautam, Founder & CEO of TRADO.",
             body, crumb="Videos",
             schema=[{"@type": "VideoObject", "name": t, "description": d,
                      "thumbnailUrl": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
                      "embedUrl": f"https://www.youtube-nocookie.com/embed/{vid}",
                      "uploadDate": TODAY} for t, when, d, vid in VIDEOS])

    # Contact
    body = f"""
{head("Contact", 'Let\'s <span class="grad">talk</span>',
      "Interviews, podcasts, speaking invitations, partnerships, or a good question about trading systems. I read everything and reply to what I can.")}
<section class="cta panel" style="margin-top:28px">
  <div>
    <h2 class="email">{CONTACT_EMAIL}</h2>
    <p>For TRADO product support, please write to <a href="mailto:team@trado.trade">team@trado.trade</a> instead.</p>
  </div>
  <p class="actions"><a class="button" href="mailto:{CONTACT_EMAIL}?subject=Enquiry%20from%20shubhendragautam.com">Send an email</a></p>
</section>
<section class="block">
  <div class="head"><div><p class="eyebrow">Elsewhere</p><h2>Find me online</h2></div></div>
  <ul class="chips">
    <li><a class="chip-item" href="https://www.linkedin.com/in/shubhendragautam/" rel="me noopener">LinkedIn <small>Most active</small></a></li>
    <li><a class="chip-item" href="https://x.com/Shubhendra_07" rel="me noopener">X <small>@Shubhendra_07</small></a></li>
    <li><a class="chip-item" href="https://github.com/shubhendrag1" rel="me noopener">GitHub <small>shubhendrag1</small></a></li>
  </ul>
</section>
"""
    page("/contact/", "Contact | Shubhendra Gautam",
         "Contact Shubhendra Gautam for media, speaking and partnership enquiries.",
         body, crumb="Contact",
         schema=[{"@type": "ContactPage", "url": f"{DOMAIN}/contact/", "about": {"@id": f"{DOMAIN}/#person"}}])

    # 404
    body = head("404", "Order not filled", 'That page does not exist. <a href="/">Go back to the home page</a>.')
    doc_path = OUT / "404"
    page("/404/", "Page not found | Shubhendra Gautam", "Page not found.", body, noindex=True)
    (OUT / "404.html").write_text((doc_path / "index.html").read_text(encoding="utf-8"), encoding="utf-8")

    # robots.txt, sitemap.xml, favicon
    bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "PerplexityBot", "Google-Extended"]
    robots = "User-agent: *\nAllow: /\n\n# AI search and assistant crawlers are welcome\n"
    robots += "".join(f"User-agent: {b}\nAllow: /\n" for b in bots)
    robots += f"\nSitemap: {DOMAIN}/sitemap.xml\n"
    (OUT / "robots.txt").write_text(robots)

    urls = ["/", "/about/", "/journey/", "/trado/", "/writing/", "/gallery/", "/press/", "/contact/"]
    if VIDEOS:
        urls.insert(5, "/videos/")
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{DOMAIN}{u}</loc><lastmod>{TODAY}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    (OUT / "sitemap.xml").write_text(sm)

    (OUT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1">'
        '<stop stop-color="#7a76ff"/><stop offset="1" stop-color="#7fe4ff"/></linearGradient></defs>'
        '<rect width="64" height="64" rx="16" fill="url(#g)"/>'
        '<text x="32" y="42" font-family="Inter,Arial,sans-serif" font-size="26" font-weight="800" text-anchor="middle" fill="#07081a">SG</text></svg>')

    (OUT / "style.css").write_text((Path(__file__).parent / "theme.css").read_text())
    # Google Search Console ownership file: must stay at the site root
    (OUT / "google0e3b3667e2b0b3d6.html").write_text("google-site-verification: google0e3b3667e2b0b3d6.html")
    shutil.copytree(Path(__file__).parent / "assets", OUT / "assets", dirs_exist_ok=True)
    # IndexNow (Bing, Yandex and others): the key file must sit at the site root, named after the key
    indexnow = (Path(__file__).parent / "assets" / "indexnow-key.txt").read_text().strip()
    (OUT / f"{indexnow}.txt").write_text(indexnow)
    # browsers and Google look for these two at the site root
    for icon in ("favicon.ico", "apple-touch-icon.png"):
        shutil.copy(Path(__file__).parent / "assets" / icon, OUT / icon)
    print("Built", len(list(OUT.rglob("*.html"))), "pages into", OUT)


if __name__ == "__main__":
    build()
