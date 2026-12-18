"""Hinglish / Hindi (romanised + Devanagari) / English phrase lexicon.

Keep everything lowercase. Multi-word phrases are space separated.
Extend these tables to support more dishes — no code changes needed.
"""

# canonical -> metadata. `vague` = practical estimate used when the cook says "thoda sa"/"itna".
INGREDIENTS: dict[str, dict] = {
    "carrot": {"name": "Carrots (grated)", "aliases": ["gajar", "gaajar", "carrot", "carrots", "गाजर"], "vague": "~1 kg"},
    "milk": {"name": "Full-cream milk", "aliases": ["doodh", "dudh", "milk", "दूध", "दुध"], "vague": "~1 litre"},
    "ghee": {"name": "Ghee", "aliases": ["ghee", "ghi", "घी", "घीं", "गी"], "vague": "~2 tbsp"},
    "sugar": {"name": "Sugar", "aliases": ["cheeni", "chini", "shakkar", "sugar", "चीनी", "चिनी", "शक्कर", "शकर"], "vague": "~1/2 cup (adjust to taste)"},
    "cardamom": {"name": "Cardamom powder", "aliases": ["elaichi", "ilaichi", "cardamom", "इलायची", "इलाइची"], "vague": "~1/2 tsp (4-5 pods, crushed)"},
    "khoya": {"name": "Khoya / mawa", "aliases": ["khoya", "khoa", "mawa", "खोया", "मावा"], "vague": "~100 g"},
    "cashew": {"name": "Cashews (chopped)", "aliases": ["kaju", "cashew", "cashews", "काजू"], "vague": "~8-10 pieces"},
    "almond": {"name": "Almonds (sliced)", "aliases": ["badam", "almond", "almonds", "बादाम"], "vague": "~8-10 pieces"},
    "raisin": {"name": "Raisins", "aliases": ["kishmish", "raisin", "raisins", "किशमिश"], "vague": "~1 tbsp"},
    "salt": {"name": "Salt", "aliases": ["namak", "salt", "नमक"], "vague": "a pinch"},
    "water": {"name": "Water", "aliases": ["paani", "pani", "water", "पानी"], "vague": "~1/4 cup"},
}

DISHES: dict[str, list[str]] = {
    "Gajar ka Halwa": ["gajar ka halwa", "gajar halwa", "गाजर का हलवा", "गाजर का हल्वा", "गाजर का हलुआ"],
    "Suji ka Halwa": ["suji ka halwa", "sooji halwa"],
    "Kheer": ["kheer", "खीर"],
}

VAGUE_QUANTITY: list[str] = [
    "thoda sa", "thodi si", "thoda", "thodi", "zara sa", "bas itna", "itna sa", "itna", "itni",
    "andaaz se", "andaz se", "swaad anusaar", "swad anusar", "a little", "some", "a bit",
    "थोड़ा सा", "थोड़ी सी", "थोड़ा", "थोड़ी", "थोडा", "जरा सा", "इतना", "इतनी", "अंदाज़ से", "अंदाज से", "स्वाद अनुसार",
]

NUMBER_WORDS: dict[str, str] = {
    "ek": "1", "do": "2", "teen": "3", "char": "4", "chaar": "4", "paanch": "5", "aadha": "1/2",
    "adha": "1/2", "dedh": "1.5", "dhai": "2.5", "one": "1", "two": "2", "three": "3", "half": "1/2",
    "एक": "1", "दो": "2", "तीन": "3", "चार": "4", "पांच": "5", "आधा": "1/2", "डेढ़": "1.5",
}

UNITS: dict[str, str] = {
    "kilo": "kg", "kg": "kg", "किलो": "kg", "gram": "g", "grams": "g", "g": "g", "ग्राम": "g",
    "litre": "litre", "liter": "litre", "litres": "litre", "लीटर": "litre",
    "chammach": "tbsp", "chamach": "tbsp", "spoon": "tbsp", "tbsp": "tbsp", "चम्मच": "tbsp", "चमच": "tbsp", "चमचा": "tbsp", "चम्मच": "tbsp", "कप": "cup", "ग्राम": "g",
    "cup": "cup", "cups": "cup", "katori": "katori (~3/4 cup)", "कटोरी": "katori (~3/4 cup)",
    "chutki": "pinch", "pinch": "pinch", "चुटकी": "pinch",
}

VISUAL: list[str] = [
    "rang", "color", "colour", "aisa", "aise", "aisi", "is tarah", "dekho", "dekhiye", "jab tak",
    "until", "brown", "sunehra", "golden", "gaadha", "gadha", "thick", "khushboo", "smell",
    "naram", "soft", "chhodne", "chhod de", "chhodne lage", "sukh", "dry", "like this",
    "रंग", "ऐसा", "ऐसे", "ऐसी", "देखो", "देखिए", "जब तक", "गाढ़ा", "गाढा", "खुशबू", "सुनहरा", "भूरा", "नरम",
]

# phrase -> instruction template. "{obj}" is replaced by the ingredients said in that sentence.
ACTIONS: dict[str, str] = {
    "daal do": "Add {obj}", "daalo": "Add {obj}", "daal": "Add {obj}", "dalo": "Add {obj}",
    "daalenge": "Add {obj}", "add": "Add {obj}",
    "bhuno": "Roast {obj}", "bhunna": "Roast {obj}", "bhunenge": "Roast {obj}", "roast": "Roast {obj}",
    "saute": "Saute {obj}",
    "pakne do": "let it cook", "pakao": "Cook {obj}", "pakayenge": "Cook {obj}", "cook": "Cook {obj}",
    "chalate raho": "keep stirring", "chalao": "Stir {obj}", "milao": "Mix {obj}", "mix": "Mix {obj}",
    "stir": "Stir {obj}",
    "ubaal": "bring {obj} to a boil", "ubalne do": "bring {obj} to a boil", "boil": "bring {obj} to a boil",
    "kaddukas": "Grate {obj}", "grate": "Grate {obj}", "chheel": "Peel {obj}", "peel": "Peel {obj}",
    "dho": "Wash {obj}", "wash": "Wash {obj}",
    "dhak do": "cover the pan", "cover": "cover the pan", "sajao": "Garnish with {obj}", "garnish": "Garnish with {obj}",
    "band kar do": "turn off the heat", "gas band": "turn off the heat",
    "डाल दो": "Add {obj}", "डालो": "Add {obj}", "डाल": "Add {obj}", "डालें": "Add {obj}",
    "भूनो": "Roast {obj}", "भून": "Roast {obj}", "पकाओ": "Cook {obj}", "पकने दो": "let it cook",
    "चलाते रहो": "keep stirring", "चलाओ": "Stir {obj}", "मिलाओ": "Mix {obj}", "मिला दो": "Mix {obj}",
    "उबालो": "bring {obj} to a boil", "उबलने दो": "bring {obj} to a boil", "कद्दूकस": "Grate {obj}",
    "धो": "Wash {obj}", "छील": "Peel {obj}", "सजाओ": "Garnish with {obj}", "गैस बंद": "turn off the heat",
}
