# name: (russian, team, background, description)
G, M = "green", "magenta"
ROLES = {
"01_host": ("Ведущий","ведущий",G,"the mysterious master of ceremonies: slender man about 45 with a white streak in swept-back dark hair, a silver tailcoat with midnight-blue lapels and white gloves, holding a fan of face-down playing cards in one hand and a pocket watch in the other, knowing half-smile"),
"02_townsman": ("Мирный житель","мирные",G,"an ordinary townsman: round-shouldered man about 40 with a receding brown hairline, a soft beige cardigan over a checked shirt, holding a rolled newspaper and a coffee mug, kind but worried look"),
"03_townswoman": ("Мирная жительница","мирные",G,"an ordinary townswoman: woman about 30 with a messy light-brown ponytail, a blue dress with a white apron, hugging a paper grocery bag with a baguette, uneasy friendly smile"),
"04_commissioner": ("Комиссар","мирные",G,"the police commissioner: man about 50 with a square chin, tired clever eyes and stubble, a beige trench coat, a dark brown fedora and a loosened blue tie, raising a large magnifying glass, a plain gold badge on his chest"),
"05_sergeant": ("Сержант","мирные",G,"a young eager police sergeant: round-faced man about 25 with freckles, a navy uniform with brass buttons and a slightly too big police cap, saluting with one hand and holding a notebook in the other"),
"06_sheriff": ("Шериф","мирные",G,"the sheriff: lean tanned woman about 45 with a long grey-blonde braid, a wide-brimmed tan hat, a brown leather vest with a plain star badge, thumbs hooked on her belt, squinting confident look"),
"07_doctor": ("Доктор","мирные",G,"the doctor: woman about 40 with warm brown skin, dark hair in a low bun and round gold glasses, a white coat over a sky-blue blouse, a stethoscope round her neck, carrying an old brown leather medical bag, caring smile"),
"08_mistress": ("Любовница","мирные",G,"the mistress, a glamorous lady of the night city: adult woman about 35 with long dark-red wavy hair over one shoulder, an elegant floor-length burgundy velvet evening gown with a modest neckline and sleeves, long black gloves, holding a black lace fan, clever knowing smile, classy film-noir elegance"),
"09_journalist": ("Журналист","мирные",G,"the journalist: wiry man about 30 with messy chestnut hair, a hat pushed back with a blank card in the band, a pencil behind his ear, a rust-colored suit, holding a big vintage press camera with a flash, nosy excited look"),
"10_bodyguard": ("Телохранитель","мирные",G,"the bodyguard: gigantic Black man about 40 with a short flat-top haircut and a neat goatee, a tight black suit with a grey tie, small dark glasses, huge arms crossed on his chest, calm protective look"),
"11_priest": ("Священник","мирные",G,"the priest: thin elderly man with short white hair and gentle wrinkles, a black cassock with a white collar and a simple silver cross, holding a lit brass lantern, peaceful kind look"),
"12_judge": ("Судья","мирные",G,"the judge: plump man about 60 with dark brown skin, a white curled judge wig and half-moon glasses, a black robe with a white jabot, holding a wooden gavel, strict look over his glasses"),
"13_mayor": ("Мэр","мирные",G,"the mayor: portly jolly man about 55 with red cheeks and big ginger-grey mutton chops, a navy tailcoat, a gold chain of office and a red sash, holding a giant golden ceremonial key, proud smile"),
"14_immortal": ("Бессмертный","мирные",G,"the immortal: ageless woman with long silver-white hair and pale golden eyes, a deep blue cloak with a golden phoenix clasp, holding an hourglass in both hands, serene fearless smile"),
"15_lucky": ("Счастливчик","мирные",M,"the lucky one: lanky young man about 25 with sandy tousled hair and a chipped-tooth grin, an emerald green jacket with a four-leaf clover in the buttonhole, tossing a gold coin above his palm, delighted look"),
"16_vagabond": ("Бомж","мирные",G,"the street vagabond who sees everything at night: man about 60 with a bushy grey-brown beard, a crumpled hat, a patched layered brown coat and fingerless gloves, a tiny mouse peeking out of his pocket, very sharp observant eyes and a warm sly smile"),
"17_mafioso": ("Мафия","мафия",G,"a mafia member: stocky man about 40 with a crooked nose and blue-shadow stubble, a black pinstripe suit, a crimson tie and a black fedora with a crimson band, carrying a closed violin case, one-sided smirk"),
"18_mafia_lady": ("Мафия","мафия",G,"a mafia member: woman about 35 with sleek jet-black hair tied in a low ponytail, a black three-piece suit, a crimson shirt and a tilted black fedora, flipping a silver coin, ice-cold smile"),
"19_don": ("Дон мафии","мафия",G,"the mafia don: stately man about 65 with a hawk nose, thick swept-back silver hair and heavy black eyebrows, a charcoal double-breasted suit with a burgundy waistcoat, a dark coat with a fur collar draped over his shoulders, a gold signet ring, both hands resting on a cane with a silver lion head, calm heavy stare"),
"20_lawyer": ("Адвокат","мафия",G,"the mafia lawyer: thin slippery man about 45 with oily centre-parted hair and a pencil mustache, a plum three-piece suit with a gold watch chain, a briefcase overflowing with papers under one arm, one finger raised, sly smile"),
"21_hitman": ("Киллер","мафия",G,"the silent hitman: tall narrow man about 35 with pale grey eyes, a long black leather coat with the collar covering his chin, a black hat pulled low and black gloves, holding a single black rose, cold unreadable look"),
"22_two_faced": ("Двуликий","мафия",G,"the two-faced one: man about 35 with neat blond hair, a suit that is cream on the left half and black on the right half, holding a smiling white theatre mask next to his face while his own expression is a cunning scowl, no scars"),
"23_yakuza": ("Якудза","якудза",G,"a yakuza member: Japanese man about 30 with an undercut and hair tied back, a dark indigo suit with an open collar showing a flower and wave tattoo on his neck, holding a closed folding fan, sharp daring look"),
"24_yakuza_boss": ("Босс якудзы","якудза",G,"the yakuza boss: Japanese woman about 60 with silver-streaked black hair in an elegant updo with a gold hairpin, a black kimono with golden cranes, holding an open red folding fan at her chest, majestic icy calm"),
"25_maniac": ("Маньяк","одиночки",G,"the maniac: wiry man about 40 with wild straw-colored hair sticking out, very wide unblinking eyes with tiny pupils and a far too wide grin, a long grey raincoat and yellow rubber gloves, a cracked white porcelain mask pushed up on the side of his head, creepy but suitable for a family film, no blood"),
"26_suicide": ("Самоубийца","одиночки",G,"the tragicomic loser who wants everybody to vote against him: lanky man about 40 with a long drooping face, big sad eyes and dark circles, a rumpled black suit with an oversized white ruff collar like a sad theatre clown, holding a wilted daisy in one hand and pointing at himself with the other, pleading crooked half-smile"),
"27_werewolf": ("Оборотень","одиночки",G,"the werewolf: a burly man in the middle of turning into a wolf, brown fur on his cheeks and arms, pointed furry ears, amber eyes and small fangs, a torn waistcoat and shirt with a broken pocket watch chain, clawed hands raised, half scared and half fierce"),
"28_thief": ("Вор","одиночки",G,"the thief: nimble petite woman about 28 with a short dark pixie cut, a black eye mask, a charcoal hooded jacket and a grey flat cap, a bulging sack over her shoulder with a pearl necklace hanging out, a finger at her lips, playful look"),
}
BG = {G: "pure flat chroma-key green (#00FF00)", M: "pure flat chroma-key magenta (#FF00FF)"}
def prompt(k):
    ru, team, bg, d = ROLES[k]
    return f"""Generate one vertical image, aspect ratio 2:3, at the highest resolution available: a single character for a playing card.

CHARACTER: {d}.

COMPOSITION
- One character only, shown from the head to the middle of the thighs, centered, facing the viewer. Both hands and all props are completely visible.
- Clear empty space above the head and at both sides. Nothing touches the top, left or right edge. The body is cut only by the bottom edge.
- Strong readable silhouette, expressive pose.

BACKGROUND
- The whole background is one {BG[bg]} color, perfectly even: no gradient, no shadow, no floor, no glow, no scenery, no frame.
- The character has no {bg} color on the clothes, props or skin, and no {bg} light reflected on it. Crisp clean edges.

STYLE
- True 3D computer-generated render of a sculpted 3D model in the look of a modern family animated feature film: soft shadows, ambient occlusion, subsurface scattering in the skin, glossy eyes with reflections, individually groomed hair, very detailed fabric, metal and leather.
- Slightly caricatured: big expressive eyes, exaggerated nose, chin, eyebrows and hairstyle, soft rounded shapes.
- Warm neutral key light from the upper left, thin neutral white rim light, rich saturated colors, 1930s noir-town costume design.
- Not a 2D drawing: no outlines, no ink lines, no hatching, no painted look.
- No text, letters, numbers, logos or watermarks. The face is invented and does not resemble any real person or existing film character."""
def key_of(n): return next(k for k in ROLES if k.startswith(n + "_"))
def prompt2(pair):
    a, b = (ROLES[key_of(n)] for n in pair.split("_")[1:])
    bg = a[2]; assert bg == b[2] or "15" in pair
    bg = M if "15" in pair else G
    t = _single(key_of(pair.split("_")[1]))
    style = t[t.index("STYLE"):].replace("The face is invented and does", "The faces are invented and do")
    return f"""Generate one horizontal image, aspect ratio 4:3, at the highest resolution available: two separate characters for two different playing cards, side by side.

LEFT HALF: {a[3]}.

RIGHT HALF: {b[3]}.

COMPOSITION
- Exactly two characters. Each one stands in the exact center of its own half and faces the viewer. They do not interact and do not look at each other.
- A wide empty gap of background between them: nothing from the left character crosses the middle of the image, and nothing from the right character does either.
- Both are shown from the head to the hips at the same large scale, filling about 90% of the image height. Hands and props are completely visible.
- A little empty space above the heads and at the sides. The bodies are cut only by the bottom edge.
- Strong readable silhouettes, expressive poses.

BACKGROUND
- The whole background is one {BG[bg]} color, perfectly even: no gradient, no shadow, no floor, no glow, no scenery, no frame, no dividing line.
- The characters have no {bg} color on the clothes, props or skin, and no {bg} light reflected on them. Crisp clean edges.

{style}"""
_single = prompt
def prompt(k): return prompt2(k) if k.startswith("pair_") else _single(k)
BACK = """Generate one vertical image, aspect ratio 2:3, at the highest resolution available: the BACK SIDE of a playing card for a 1930s noir party game about the mafia.

DESIGN
- Flat, front-on view of the card back artwork itself, filling the whole image edge to edge. No table, no hand, no perspective, no rounded corners, no surrounding background.
- Point symmetry like a classic playing card: the bottom half is exactly the top half rotated by 180 degrees.
- Center: a round golden art-deco medallion with a dark crimson rose, seen exactly from above.
- Above the medallion: a black fedora hat with a crimson band over a black eye mask. Below the medallion: the same hat and mask upside down.
- Field: deep burgundy velvet with a fine repeating art-deco fan pattern in dark gold.
- Border: an even double golden art-deco frame close to the edges with a small identical ornament in all four corners.

STYLE
- True 3D computer-generated render in the look of a modern family animated feature film: sculpted glossy gold relief, soft velvet, soft felt, gentle shadows, rich colors of burgundy, black and gold.
- Perfectly centered, crisp and clean. Not a flat 2D drawing.
- No text, letters, numbers, card suits, logos, watermarks, people or weapons."""
_prev = prompt
def prompt(k): return BACK if k.startswith("card_back") else _prev(k)
