# Карта «идея → 3D-предмет»: по английской подписи идеи (IDEAS[i][5]) правила сверху вниз, первое совпадение.
# Ручные модели (idea-NNN) тоже служат предметами для похожих идей. Вывод: ideas_map.json рядом.
# Запуск: python3 map_ideas.py ../../ideas.js
import json, re, sys, os
from collections import Counter

RULES = [
    # точные ручные модели и самое специфичное
    (r"wing nut", "idea-796"), (r"faucet|tap handle|mixer tap", "idea-426"),
    (r"headphone hook", "idea-003"), (r"handlebar|bike phone", "a-bike"), (r"phone keychain", "a-keychain"), (r"painting handle", "a-brush"), (r"jump rope", "a-dumbbell"), (r"photo frame light|edge lit", "idea-720"),
    (r"robot dog|robot pet|biped|walking robot|robot vacuum|drawing robot", "idea-221"),
    (r"alphabet blocks|number blocks|jenga|dominoes|blocks", "idea-098"),
    (r"pin brooch|painted statue|character figure|statue|figurine|nativity|figures?\b", "idea-110"),
    (r"\bnut\b|bolt|washer|screw cap|wall plug|anchor|nail screw", "a-bolt"),
    (r"stencil|ruler|template|angle|french curve|center finder|drill guide|jig|screen corner", "a-ruler"),
    (r"hydraulic arm", "a-robot-arm"), (r"filament guide", "a-spool"), (r"shoe horn", "a-scoop"),
    (r"camping chair", "a-tent"), (r"periodic table", "a-letters"), (r"slipper soles", "a-foot"),
    (r"pattern weights|paper weight", "a-pyramid"), (r"rain gauge", "a-watering-can"),
    (r"small parts bin|waste collector", "idea-025"), (r"wall art|map", "a-frame"), (r"sanding", "a-soap"),
    # праздники
    (r"dream ?catcher", "a-dreamcatcher"), (r"garland|bunting", "a-garland"),
    (r"pumpkin", "a-pumpkin"), (r"snowman", "a-snowman"), (r"ghost|spider web|halloween", "a-ghost"),
    (r"wreath", "a-wreath"), (r"snowflake", "a-snowflake"),
    (r"christmas tree|tree topper|mini tree|tree stand|cone ornaments|tree candle|tree gifts|tree bird", "a-xmas-tree"),
    (r"ornament|icicle", "a-ornament"), (r"\bbell\b", "a-bell"),
    (r"advent|calendar|countdown", "a-calendar"),
    (r"gift|present", "a-gift"), (r"heart|valentine", "a-heart"),
    (r"pom ?pom|tassel", "a-pompom"),
    (r"stitch marker|row counter|safety eyes|eyes nose|bear eyes", "a-markers"), (r"easter|\begg", "a-egg"),
    # свет
    (r"lighthouse", "a-lighthouse"), (r"lantern|camping light|headlamp", "a-lantern"),
    (r"moon lamp|globe light|globe string", "a-moon"), (r"crystal lamp|volcano lamp", "a-crystal"),
    (r"mushroom", "a-mushroom"), (r"castle", "a-castle"),
    (r"projector|rotating pattern|carousel night", "a-projector"), (r"ring light|selfie", "a-ring-light"),
    (r"light box|lightbox|product photo", "a-lightbox"),
    (r"neon|led sign|store sign|open closed|on air|led arrow|door sign|sign led|name sign letters|workshop led", "a-neon"),
    (r"house tea light|cabin diorama|diorama|book nook|dollhouse", "a-house-lamp"),
    (r"candle|tea light", "a-candle"), (r"rocket", "a-rocket"), (r"jellyfish|octopus", "a-octopus"),
    (r"owl|cat night|cat lamp|kids night light|bed night", "a-night-cat"),
    (r"book shaped lamp|book light", "a-book"), (r"ship in bottle", "a-boat"),
    (r"\blamp\b|night light", "a-lamp"),
    # электроника
    (r"clock|timer|alarm|pomodoro|metronome|sunrise", "a-clock"),
    (r"keyboard", "a-keyboard"), (r"macropad|lighting control panel|arcade joystick", "a-macropad"),
    (r"arcade", "a-arcade"), (r"console|handheld|controller charging|controller console", "a-console"),
    (r"speaker|radio|visualizer", "a-speaker"),
    (r"robot arm|mechanical hand|crane|catapult", "a-robot-arm"), (r"hexapod|spider|crab robot", "a-spider"),
    (r"rover|tank|chassis", "a-rover"), (r"quadcopter|drone", "a-drone"),
    (r"bird feeder|bird ?house|insect hotel|bird bath|christmas tree bird", "a-birdhouse"),
    (r"camera|\blens\b|webcam|shutter", "a-camera"), (r"microphone", "a-mic"),
    (r"wind turbine|weather vane", "a-turbine"), (r"solar battery|solar panel", "a-solar"),
    (r"co2|air quality|humidity|light sensor|leak|door sensor|window sensor|motion sensor|sensor case|data logger|thermometer|temperature|weather station|greenhouse sensor|soil moisture|visitor counter|volume indicator|sensors", "idea-384"),
    (r"power bank|18650|battery", "idea-365"),
    (r"raspberry|pi zero|pi pico|pi case|arduino|esp32|\besp\b|usb tester|ir remote|pwm fan|power supply|soldering station|cpu", "a-pi"),
    (r"\bfan\b|fans|cooling|cooler", "a-fan"),
    (r"buttons set|toggle|cardigan|nose button|pillow buttons|blanket buttons|button cushion|button jar|clasp", "a-button"),
    (r"doorbell|smart button|call button|talking button|button case|simon game|roulette|counter display", "a-push-button"),
    (r"remote", "a-remote"),
    (r"laptop|monitor stand|riser", "a-laptop-stand"),
    (r"tablet|ebook|recipe holder|reader stand", "a-tablet"),
    (r"charging|charger|\bdock\b|wireless|usb hub|mug warmer", "a-charger"),
    (r"headphone|earbuds|airpods", "a-headphones"),
    (r"phone", "idea-001"),
    # дом, кухня, ванная
    (r"toothbrush|toothpaste", "a-toothbrush"), (r"soap|sponge", "a-soap"),
    (r"knife", "a-knife-block"), (r"scissors", "a-scissors"),
    (r"cookie|cutter|gingerbread", "a-cutter"), (r"rolling pin|embossed", "a-rolling-pin"),
    (r"cupcake|piping", "a-cupcake"), (r"cake|pastry", "a-cake"),
    (r"ice cube|candy tray|molds?\b", "a-ice-tray"), (r"pepper mill", "a-mill"),
    (r"spice", "a-spice"), (r"pill|medication", "a-pills"),
    (r"paper towel|paper roll|foil wrap|paper bag holder", "a-paper-roll"),
    (r"tape", "a-tape"), (r"door stop|doorstop|door stopper", "a-doorstop"),
    (r"hose reel|hose holder", "a-hose-reel"),
    (r"pipe|hose adapter|reducer|vacuum hose|strainer", "a-pipe-clip"),
    (r"hamster", "a-wheel-pet"), (r"caster|wheel", "a-caster"),
    (r"bearing|bushing|spacer|lazy susan|pulley", "a-bearing"),
    (r"gear|gearbox|mechanism|engine model|newton|planetary|wind up", "a-gear"),
    (r"screwdriver|tool handle|file handle|garden tool handle", "a-screwdriver"),
    (r"yarn bowl|yarn basket|ball winder", "a-yarn-bowl"),
    (r"crochet hook|knitting needle", "a-crochet-hook"),
    (r"pencil grip|marker grip|marker cap", "a-marker"),
    (r"pegboard|tool organizer|wall tool|tool rack|tool holder|hex key|screwdriver holder|drill bit|ski wall", "a-pegboard"),
    (r"vise|helping hands|soldering|multimeter|microscope", "a-vise"),
    (r"cable|cord organizer|zip tie", "a-cable"),
    (r"carabiner|cord lock|lanyard|badge holder", "a-carabiner"),
    (r"glasses|sleep mask", "a-glasses"),
    (r"coaster|trivet|hot pad|vase mat", "a-coaster"),
    (r"hanger", "a-hanger"),
    (r"hook|towel|mug rack|key rack|key holder|apron|mug hooks", "a-hook"),
    (r"mug|cup holder|coffee pod|tea bag|kettle", "a-mug"),
    (r"bowl|feeder|food dispenser", "a-bowl"),
    (r"scoop|spoon|spork|ladle|utensil", "a-scoop"),
    (r"\bjar\b|jar lid", "a-jar"), (r"bottle", "a-bottle"),
    (r"shelf|ladder|bracket|shoe rack", "a-shelf"),
    (r"\bhandles?\b|\bpull\b|lever|grip cover", "a-pull"), (r"knob", "a-knob"),
    (r"foot|feet|leveler|leveling|chair leg|rocking chair", "a-foot"),
    (r"hinge", "a-hinge"),
    # сад, животные, транспорт, спорт, музыка
    (r"watering|drip", "a-watering-can"), (r"label|stake|marker garden|garden markers", "a-stake"),
    (r"seed|seedling", "a-seedling"), (r"greenhouse", "a-greenhouse"),
    (r"chime", "a-chime"),
    (r"planter|plant|\bpot\b|succulent|cactus|herb|terrarium", "a-planter"),
    (r"\bbird\b", "a-bird"),
    (r"float", "a-float"), (r"fish|aquarium|lure", "a-fish"),
    (r"dinosaur|\bdino", "a-dino"), (r"flexi|articulated|caterpillar|snake|dragon", "a-flexi"),
    (r"\bcat\b|scratching", "a-cat"),
    (r"dog id|pet tag|id tag", "a-bone-tag"), (r"tracker", "a-keychain"),
    (r"\bdog\b|puppy", "a-dog"), (r"\bpet\b", "a-paw"),
    (r"bike|bicycle|scooter|handlebar|valve", "a-bike"),
    (r"\bcar\b|trunk|headrest|handbrake|glove box|dashboard|parking|windshield|rc car", "a-car"),
    (r"train", "a-train"), (r"boat|ship", "a-boat"), (r"airplane|glider|\bplane\b", "a-plane"),
    (r"tent", "a-tent"), (r"whistle", "a-whistle"),
    (r"dumbbell|yoga|jump rope", "a-dumbbell"), (r"dart", "a-darts"),
    (r"racket|tennis", "a-racket"), (r"bowling", "a-bowling"),
    (r"maze|labyrinth", "a-maze"),
    (r"guitar pick|\bpick\b|capo", "a-pick"), (r"guitar|ukulele|kalimba|harmonica", "a-guitar"),
    (r"vinyl|record", "a-vinyl"), (r"cassette", "a-cassette"),
    (r"compass", "a-compass"), (r"\bball\b|foosball|football", "a-ball"),
    # рукоделие, творчество
    (r"embroidery|hoop", "a-hoop"), (r"macrame|plant hanger", "a-macrame"),
    (r"loom|weaving|spindle|carder|knitting nancy|blocking boards|bracelet board", "a-loom"),
    (r"pin ?cushion|hedgehog", "a-pincushion"),
    (r"bracelet|beads|charm|necklace", "a-bracelet"), (r"earring|stud", "a-earrings"),
    (r"ring box|ring holder|wedding ring|jewelry", "a-ring-box"),
    (r"spool|thread", "a-spool"),
    (r"bookmark|book holder|\bbook\b|reading", "a-book"),
    (r"mirror", "a-mirror"), (r"photo|frame|collage|postcard", "a-frame"),
    (r"easel", "a-easel"), (r"palette", "a-palette"),
    (r"brush|paint", "a-brush"), (r"stamp", "a-stamp"),
    (r"pencil|pen holder|pen stand|marker|pastel|calligraphy|eraser|stapler|drumstick", "idea-002"),
    (r"keychain|key chain|souvenir|pendant|key card|car key|badges", "a-keychain"),
    (r"sign|door hanger|menu|qr|price tag|place card|house number|name badge", "a-sign"),
    (r"letters|braille|\bname\b", "a-letters"),
    (r"magnet", "a-magnet"),
    (r"\bhat\b|head stand", "a-hat"), (r"vase|flower|bouquet|tulip", "a-vase"),
    (r"basket", "a-basket"), (r"mobile", "a-mobile"),
    # игры и обучение
    (r"fidget cube|puzzle cube|\bcube\b", "a-cube"),
    (r"puzzle|jigsaw", "a-puzzle"), (r"spinner|fidget|pop it", "a-spinner"), (r"\btop\b", "a-top"),
    (r"stacker", "a-stacker"), (r"sorter", "a-sorter"),
    (r"abacus|fraction|balance scale", "a-abacus"), (r"globe", "a-globe"),
    (r"atom|molecule", "a-atom"), (r"dna", "a-dna"),
    (r"pyramid|geometric|solids", "a-pyramid"),
    (r"eiffel|tower|city building|architecture|spine|cell model", "a-tower"),
    (r"windmill", "a-windmill"), (r"bridge", "a-bridge"), (r"solar system|planet", "a-planet"),
    (r"dice tower|dice tray", "a-dice-tower"), (r"dice|d20", "a-dice"),
    (r"chess|miniature|terrain|game master", "a-chess"),
    (r"card|deck|playing", "a-cards"),
    (r"chips|tokens|game pieces|board game|checkers|tic tac toe|players|score", "a-chips"),
    (r"puppet|marionette|shadow", "a-puppet"), (r"doll|armature|skeleton|jointed|ball joint", "a-doll"),
    (r"robot", "idea-221"), (r"animal|toy|roly|kaleidoscope|rattle|sensory", "idea-110"),
    (r"star", "a-star"),
    # общие формы — последними
    (r"\blights?\b|led\b|spotlight|glow ball", "a-lamp"),
    (r"yarn|crochet|knit|amigurumi|tension|wool|stitch", "a-yarn"),
    (r"clip|clips|pegs?\b", "a-clip"),
    (r"case|enclosure|housing|display|sensor|monitor", "a-case"),
    (r"cap|plug|cover|stopper|\bend\b|collar|guard|fender|protector", "a-cap"),
    (r"organizer|tray|caddy|insert|bins|gridfinity|drawer|holder|rack|dispenser|container", "idea-025"),
    (r"box|storage|chest|sewing", "a-box"),
    (r"stand|tripod|dock|mount", "idea-001"),
]


# идеи со своей ручной моделью всегда берут её
HAND = set(re.findall(r'@model\("(idea-\d+)"\)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_ideas_hand.py"), encoding="utf-8").read()))


# точечные назначения (03.12): overrides_*.json рядом, {"idea-NNN": "предмет"} — разбивка крупных групп на свои предметы;
# сильнее правил, слабее ручной модели идеи
OVR = {}
for _f in sorted(__import__("glob").glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "overrides_*.json"))):
    OVR.update(json.load(open(_f, encoding="utf-8")))


def main(ideas_js):
    src = open(ideas_js, encoding="utf-8").read()
    ideas = json.loads(src[src.index("["):src.rindex("]") + 1])
    out, miss = {}, []
    for it in ideas:
        slug, en = it[4], it[5].lower()
        tgt = slug if slug in HAND else OVR.get(slug) or next((t for pat, t in RULES if re.search(pat, en)), None)
        if tgt is None: miss.append(f"{slug} {en}"); tgt = "a-box"
        out[slug] = tgt
    here = os.path.dirname(os.path.abspath(__file__))
    json.dump(out, open(os.path.join(here, "ideas_map.json"), "w"), ensure_ascii=False, indent=0, sort_keys=True)
    c = Counter(out.values())
    print(len(out), "идей,", len(c), "предметов; без правила:", len(miss))
    for m in miss: print("  MISS", m)
    print(" ".join(f"{k}:{v}" for k, v in c.most_common()))


if __name__ == "__main__":
    main(sys.argv[1])
