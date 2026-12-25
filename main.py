
# 窓の中の監視者
from gameLoop import SimpleTimer
from sprite import *


# Music setup
music_mainDaytime = Sound("second-breeze-l2.mp3")
music_mainDaytime.loop(True)
music_mainDaytime.play()
music_mainNighttime = Sound("[ALTERNATIVE] Mary's theme Puppet (Out of tune).mp3")
music_mainNighttime.loop(True)
doorSoundEffect = Sound("DOOR CREAKING SOUND EFFECT - FREE.mp3")
start_music = Sound("Rory in early 20s - その箱の中に入る.mp3")
start_music.loop(True)

timer = SimpleTimer(60)

# State flags
showing_starter = False
showing_wip = False
starter_music_playing = False

frame_count = 0
TITLE_DELAY = 3 * 60
starter_start_frame = 0

# Instructions/guide
print("HELP: ")
print("Move with WASD or the arrow keys")
print("click the canvas/screen in order to turn it into night!")
print("Walking animations play while moving")
print("How to interact with objects:")
print("Approach furniture and press E to interact.")
print("Walk into the bottom-left exit to leave after nightfall.")
print("HAVE FUN!!")

print("~Credits~")
print("--Music--")
print("second-breeze-l2.mp3  -- composed by Mathew (Pentac)")
print(" Mary's theme Puppet(Out of tune) -- played by Bluerra-sai")
print("--Object Sprites--")
print("all objects and background were either taken")
print( "directly or used as a reference from the")
print("official OMORI Wiki and Spriters Resource")
print("--Character Sprites--")
print("Ruby is all self drawn and planned, her outfit has no real reference,")
print("nore does her appearance. Animation wise, references from Spriters Resource")
print("were used for some of the animations.")
print("--LINKS (sprite related)--")
print("https://www.spriters-resource.com/pc_computer/omori/")
print("https://omori.fandom.com/wiki/SUNNY%27S_HOUSE")
print("--LINKS (music related)--")
print("Pentac(Mathew):")
print("https://sptfy.in/pentac")
print("Bluerra-sai:")
print("https://open.spotify.com/artist/3WciAVM3DxjIWwV3aSugVa")
# main charcter because what the fuck are you supposed to play with otherwise?
ruby = Sprite("front-no-animation-Ruby-sprite.png", 332, 235)

OBJECT_LAYOUT = {
    "bed":       (565, 340),
    "fishbowl":  (570, 130),
    "window":    (355, 477),
    "desk":      (100, 200),
    "sketchbook":(452, 452),
    "chair":     (178, 247),
    "painting":  (487, 497),
    "bookshelf": (107, 420),
}

# sizing because everything's really tiny
OBJECT_SIZES = {
    "bed": (96, 147), "fishbowl": (96, 96),
    "window": (96, 96), "desk": (96, 150),
    "sketchbook": (48, 48), "chair": (96, 96),
    "painting": (96, 48), "bookshelf": (246, 153),
}

DAY_ASSETS = {
    "bed": "bed-purple.png", "fishbowl": "fishbowl-daytime.png",
    "window": "daytime_window.png", "desk": "studydesksprite.png",
    "sketchbook": "Sketchbooksprite.png", "chair": "chairsprite.png",
    "painting": "painting.png", "bookshelf": "bookshelfsprite.png",
}
NIGHT_ASSETS = {
    "bed": "bed-purple-Night.png", "fishbowl": "fishbowl-nighttime.png",
    "window": "nighttime_window-Recovered.png",
    "desk": "studydesksprite-nighttime.png",
    "sketchbook": "sketchbooknight.png",
    "chair": "chairsprite-nighttime.png",
    "painting": "painting-nighttime.png",
    "bookshelf": "bookshelfsprite-night.png",
}

# doing stuff ig to make it like change the objects smoothly since costumes don't exactly exist here?
object_order = ["bookshelf", "painting", "window", "bed",
                "desk", "chair", "sketchbook", "fishbowl"]
day_objects = {}
night_objects = {}
for name in object_order:
    x, y = OBJECT_LAYOUT[name]
    width, height = OBJECT_SIZES[name]
    day_objects[name] = Sprite(DAY_ASSETS[name], x, y, width, height)
    night_objects[name] = Sprite(NIGHT_ASSETS[name], x, y, width, height)


HITBOX_MARGIN = 12


PAINTING_REACH_DOWN = 100
WINDOW_REACH_DOWN = 100
SKETCHBOOK_REACH_DOWN = 85
REACH_DOWN = {
    "painting": PAINTING_REACH_DOWN,
    "window": WINDOW_REACH_DOWN,
    "sketchbook": SKETCHBOOK_REACH_DOWN,
}


EXIT_X = 220
EXIT_Y = 70
EXIT_WIDTH = 20
EXIT_HEIGHT = 3


OBJECT_COOLDOWN_FRAMES = 7 * 60  # seven seconds at 60 FPS
object_cooldowns = {name: 0 for name in object_order}
exit_was_touched = False


ROOM_LEFT = 119
ROOM_RIGHT = 649
ROOM_BOTTOM = 136
ROOM_TOP = 650
CORRIDOR_LEFT = 194
CORRIDOR_RIGHT = 263
CORRIDOR_BOTTOM = 64
CORRIDOR_TOP = 146  # overlaps main room to allow entering corridor


def can_walk_at(feet_x, feet_y):
    in_room = (ROOM_LEFT <= feet_x <= ROOM_RIGHT and
               ROOM_BOTTOM <= feet_y <= ROOM_TOP)
    in_corridor = (CORRIDOR_LEFT <= feet_x <= CORRIDOR_RIGHT and
                   CORRIDOR_BOTTOM <= feet_y <= CORRIDOR_TOP)
    return in_room or in_corridor


def move_ruby_safely(dx, dy):
    # Resolve axes separately: Ruby slides along a wall rather than sticking.
    feet_x, feet_y = ruby_feet()
    if dx != 0 and can_walk_at(feet_x + dx, feet_y):
        ruby.moveBy(dx, 0)
    feet_x, feet_y = ruby_feet()
    if dy != 0 and can_walk_at(feet_x, feet_y + dy):
        ruby.moveBy(0, dy)


def ruby_feet():
    return ruby.x + 48, ruby.y + 14


def touches_exit():
    px, py = ruby_feet()
    return (EXIT_X <= px <= EXIT_X + EXIT_WIDTH and
            EXIT_Y <= py <= EXIT_Y + EXIT_HEIGHT)


def object_hitbox(name):
    ox, oy = OBJECT_LAYOUT[name]
    ow, oh = OBJECT_SIZES[name]
    reach = REACH_DOWN.get(name, 0)
    return ox, oy - reach, ow, oh + reach


def touches_object(name):
    ox, oy, ow, oh = object_hitbox(name)
    px, py = ruby_feet()
    return (ox - HITBOX_MARGIN <= px <= ox + ow + HITBOX_MARGIN and
            oy - HITBOX_MARGIN <= py <= oy + oh + HITBOX_MARGIN)


def find_facing_object():
    """Prefer an object in the direction Ruby faces when zones overlap."""
    px, py = ruby_feet()
    direction = {
        "front": (0, -1), "back": (0, 1),
        "left": (-1, 0), "right": (1, 0),
    }[walk_direction]
    fx, fy = direction
    candidates = []
    for name in object_order:
        if object_cooldowns[name] > 0 or not touches_object(name):
            continue
        ox, oy = OBJECT_LAYOUT[name]
        ow, oh = OBJECT_SIZES[name]
        vx = (ox + ow / 2) - px
        vy = (oy + oh / 2) - py
        forward = vx * fx + vy * fy
        # Objects in front are always favoured over ones behind Ruby.
        # Within a group prefer the one closest to her feet.
        distance_squared = vx * vx + vy * vy
        candidates.append((0 if forward >= 0 else 1,
                           distance_squared, name))
    if not candidates:
        return None
    candidates.sort()
    return candidates[0][2]


# Each dialogue is (lines, seconds). Interact with E when inside a hitbox.
DAY_DIALOGUES = {
    "bed": (["It's day time, I can't sleep right now."], 3),
    "fishbowl": (["Momo seems content. What a relief.",
                  "When will mom come home.. I struggle with feeding her."], 4),
    "window": (["If I have free time soon I should paint",
                "the sky.. how beautiful..."], 3),
    "desk": (["I can't find the photo..? weird."], 3),
    "sketchbook": (["Entry 08/10/1968:",
                    "I'm waiting again for mum and dad! I hope they come soon!"], 4),
    "chair": (["This chair brings back many fond memories.."], 3),
    "painting": (["I remember feeling so proud for painting this",
                  "with dad. I still remember that Autumn..."], 4),
    "bookshelf": (["I remember reading so often to the point",
                   "where mom had to take my books away so I could sleep"], 4),
}
NIGHT_DIALOGUES = {
    "bed": (["I'm so tired..."], 3),
    "fishbowl": (["Momo do you see that too...? I'm scared..."], 4),
    "window": (["...?! who is that..?"], 3),
    "desk": (["A photo of mom and dad and me..."], 3),
    "sketchbook": (["Entry 08/10/1968",
                    "THERE IS NO ESCAPING. YOU WILL PERISH SOON."], 3),
    "chair": (["I wish mom would guide me through this,",
               "just like whenever I did homework with her.."], 3),
    "painting": (["Why does this look different...",
                  "something.. isn't right about my painting.."], 4),
    "bookshelf": (["if only I could bury myself within a novel",
                   "and escape my worries like usual..."], 4),
}

def start_object_dialogue(name, nighttime):
    global dialog_sprites, dialog_source, dialog_frames
    lines, duration = (NIGHT_DIALOGUES if nighttime else DAY_DIALOGUES)[name]
    dialog_sprites = []
    dialog_source = name + ("night" if nighttime else "day")
    for index, line in enumerate(lines):
        entry = TextSprite(line, 115, 180 - index * 20)
        if nighttime:
            entry.setColour(255, 255, 255)
        else:
            entry.setColour(255, 255, 255)
        dialog_sprites.append(entry)
    dialog_frames = duration * 60
    object_cooldowns[name] = OBJECT_COOLDOWN_FRAMES

# Edge detection: holding E should only start one interaction.
e_was_pressed = False
enter_was_pressed = False

# Scale all visible Ruby sprites to 3x size so they are easier to see.
SPRITE_SCALE = 3
BASE_FRAME_SIZE = 32
SCALED_FRAME_SIZE = BASE_FRAME_SIZE * SPRITE_SCALE   # 96 x 96
FRONT_IDLE_WIDTH = 20 * SPRITE_SCALE                # 60
FRONT_IDLE_HEIGHT = 30 * SPRITE_SCALE               # 90

# Walking sprites: 4 animation frames for each direction.
# Ruby remains the logical position/collision sprite.
WALK_FRAME_DELAY = 8
walk_direction = "front"
walk_frame = 0
walk_tick = 0
was_walking = False

walk_sprites = {}
for direction, prefix in [
    ("back", "backtwalk daytime ruby frame"),
    ("front", "frontwalk daytime ruby frame"),
    ("left", "lefttwalk daytime ruby frame"),
    ("right", "rightwalk daytime ruby frame"),
]:
    walk_sprites[direction] = []
    for number in range(1, 5):
        filename = prefix + str(number) + ".png"
        walk_sprites[direction].append(Sprite(filename, 300, 400, SCALED_FRAME_SIZE, SCALED_FRAME_SIZE))

# Static idle images, one for each last-facing direction.
# The front idle artwork is 20x30, so keep its original proportions.
idle_sprites = {
    "back": Sprite("backidle daytime ruby frame1.png", 300, 400, SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
    "front": Sprite("front-no-animation-Ruby-sprite.png", 300, 400, FRONT_IDLE_WIDTH, FRONT_IDLE_HEIGHT),
    "left": Sprite("leftidle daytime ruby frame1.png", 300, 400, SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
    "right": Sprite("rightidle daytime ruby frame1.png", 300, 400, SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
}

# Nighttime uses unique back/left/right sprites and shares the daytime
# front animations and front idle (no separate front-night artwork needed).
night_walk_sprites = {"front": walk_sprites["front"]}
for direction, prefix in [
    ("back", "backwalk nighttime ruby frame"),
    ("left", "leftwalk nighttime ruby frame"),
    ("right", "rightwalk nighttime ruby frame"),
]:
    night_walk_sprites[direction] = []
    for number in range(1, 5):
        filename = prefix + str(number) + ".png"
        night_walk_sprites[direction].append(
            Sprite(filename, 300, 400, SCALED_FRAME_SIZE, SCALED_FRAME_SIZE)
        )

night_idle_sprites = {
    "back": Sprite("backidle nighttime ruby frame1.png", 300, 400,
                   SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
    "front": idle_sprites["front"],
    "left": Sprite("leftidle nighttime ruby frame1.png", 300, 400,
                   SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
    "right": Sprite("rightidle nighttime ruby frame1.png", 300, 400,
                    SCALED_FRAME_SIZE, SCALED_FRAME_SIZE),
}

textSpeech = Sprite("Screenshot 2025-12-05 at 19.20.57.png", 90, 0)

# FIX 1: Make both backgrounds fit the canvas
CANVAS_WIDTH = 750
CANVAS_HEIGHT = 750

setCanvasSize(CANVAS_WIDTH, CANVAS_HEIGHT)

backgroundS = Sprite(
    "daytime_bedroom-topdown-sheet.png",
    0, 0, CANVAS_WIDTH, CANVAS_HEIGHT
)

backgroundSnight = Sprite(
    "Nighttime_bedroom-topdown-sheet.png",
    0, 0, CANVAS_WIDTH, CANVAS_HEIGHT
)

# Starts as day
backgroundS.opacity = 1.0
backgroundSnight.opacity = 1.0

# FIX 2: Five-second intro before Ruby appears
INTRO_FRAMES = 5 * 60

# Dialog state :)
dialog_frames = 0
dialog_sprites = []
dialog_source = None

# Fading (day to night)
day_opacity = 1.0
is_fading = False
fade_counter = 0
is_night = False

while True:
    frame_count += 1

    # INTRO SCREEN
    # Show background and instructions for five seconds.
    # Do not draw Ruby until the intro has finished.
    if frame_count <= INTRO_FRAMES:
        backgroundS.draw()
        for name in object_order:
            day_objects[name].draw()

        fill(255, 255, 255)
        text(
            "Walk near objects and press E to interact!",
            0, 50, 25, 'Times New Roman'
        )
        text(
            "Move with WASD or the arrow keys.",
            0, 25, 22, 'Times New Roman'
        )

        timer.tick()
        continue

    # 1. Maintenance screen
    if showing_wip:
        background(0, 0, 0)
        fill(255, 255, 255)

        text("This game is a work in process,", 130, 550, 30, 'Times New Roman')
        text("Only the Prologue", 130, 520, 30, "Times New Roman")
        text("and starter screen have been created.", 130, 490, 30, "Times New Roman")
        text("Sorry for the inconvenience!", 130, 460, 30, "Times New Roman")
        text("Director-san apologises deeply!", 130, 430, 30, "Times New Roman")
        text("(๑•́ㅿ•̀๑)ᔆᵒʳʳᵞ", 130, 400, 30, "Times New Roman")

        # ESC closes maintenance screen
        if isKeyPressed(KEY_ESC):
            showing_wip = False

        timer.tick()
        continue

    # 2. Opens maintenance screen (not when showing the title).
    if isKeyPressed(KEY_ENTER) and dialog_frames == 0 and not showing_starter:
        showing_wip = True
        timer.tick()
        continue

    # 3. Starter screen and door music
    if showing_starter:

        # Switch to starter music once
        if not starter_music_playing:
            music_mainDaytime.stop()
            music_mainNighttime.stop()
            start_music.loop(True)
            start_music.play()
            starter_music_playing = True
            starter_start_frame = frame_count

        background(0, 0, 0)
        ruby.opacity = 0.0
        backgroundS.opacity = 0.0
        backgroundSnight.opacity = 0.0

        fill(255, 255, 255)

        if frame_count - starter_start_frame >= TITLE_DELAY:
            text("   窓の中の監視者", 130, 550, 50, 'Times New Roman')
            text("-The Watcher in the Window-", 150, 520, 30, "Times New Roman")

            # Flicker: show 30 frames, hide 30 frames
            if (frame_count // 30) % 2 == 0:
                text(
                    "       Press Enter Key to start new game!",
                    100, 500, 20, "Times New Roman"
                )

        # Enter on title actually starts a fresh round, not the maintenance screen.
        enter_pressed = isKeyPressed(KEY_ENTER)
        if enter_pressed and not enter_was_pressed and frame_count - starter_start_frame >= TITLE_DELAY:
            showing_starter = False
            music_mainNighttime.stop()
            music_mainDaytime.stop()
            start_music.loop(True)
            start_music.play()
            ruby.x = 332
            ruby.y = 235
            walk_direction = "front"
            walk_frame = 0
            walk_tick = 0
            was_walking = False
            day_opacity = 1.0
            is_night = False
            is_fading = False
            fade_counter = 0
            dialog_frames = 0
            exit_was_touched = False
            for name in object_order:
                object_cooldowns[name] = 0
        enter_was_pressed = enter_pressed
        timer.tick()
        continue

    # 4. MAIN GAME

    # Movement and direction-aware walking animation.
    # PyAngelo Y increases upward, so UP displays Ruby's back.
    dx = 0
    dy = 0
    if isKeyPressed(KEY_UP) or isKeyPressed(KEY_W):
        dy += 1
    if isKeyPressed(KEY_DOWN) or isKeyPressed(KEY_S):
        dy -= 1
    if isKeyPressed(KEY_LEFT) or isKeyPressed(KEY_A):
        dx -= 1
    if isKeyPressed(KEY_RIGHT) or isKeyPressed(KEY_D):
        dx += 1

    walking = dx != 0 or dy != 0
    if walking:
        move_ruby_safely(dx, dy)
        if dx < 0:
            new_direction = "left"
        elif dx > 0:
            new_direction = "right"
        elif dy > 0:
            new_direction = "back"
        else:
            new_direction = "front"

        if not was_walking or new_direction != walk_direction:
            walk_frame = 0
            walk_tick = 0
        else:
            walk_tick += 1
            if walk_tick >= WALK_FRAME_DELAY:
                walk_tick = 0
                walk_frame = (walk_frame + 1) % 4
        walk_direction = new_direction
    else:
        # Stand still facing the last walking direction.
        # Rendering below now selects its dedicated idle image.
        walk_frame = 0
        walk_tick = 0
    was_walking = walking

    # Handle day-to-night fade
    if mouseIsPressed and (not is_fading) and day_opacity == 1.0:
        is_fading = True

    if is_fading:
        fade_counter += 1

        if fade_counter >= 30:
            fade_counter = 0
            day_opacity -= 0.1

            if day_opacity <= 0.0:
                day_opacity = 0.0
                is_fading = False
                is_night = True
                # Switch background music once, when night fully arrives.
                music_mainDaytime.stop()
                music_mainNighttime.loop(True)
                music_mainNighttime.play()

    # Draw in layers: first night, then day with fading opacity.
    # The furniture changes in sync with the background.
    backgroundSnight.opacity = 1.0
    backgroundS.opacity = day_opacity
    backgroundSnight.draw()
    for name in object_order:
        night_objects[name].draw()

    if day_opacity > 0.0:
        backgroundS.draw()
        for name in object_order:
            day_objects[name].opacity = day_opacity
            day_objects[name].draw()

    # Decrease cooldowns so recently-used objects can't steal E interactions.
    for name in object_order:
        if object_cooldowns[name] > 0:
            object_cooldowns[name] -= 1

    # The small exit works on contact, without needing E.
    at_exit = touches_exit()
    if at_exit and not exit_was_touched and dialog_frames == 0:
        if is_night:
            doorSoundEffect.play()
            showing_starter = True
            starter_music_playing = False
        else:
            dialog_sprites = [TextSprite("You should explore the game more!", 115, 180)]
            dialog_sprites[0].setColour(255, 255, 255)
            dialog_source = "exitday"
            dialog_frames = 3 * 60
    exit_was_touched = at_exit

    # Pick the closest object in Ruby's facing direction, not simply
    # the first object in the list. This helps with desk/chair overlap.
    touched = find_facing_object()

    # On-screen interaction prompt (after the introductory instructions).
    if touched is not None and dialog_frames == 0 and not showing_starter:
        fill(255, 255, 255)
        text("Press E to interact!", 0, 50, 30, 'Times New Roman')

    # Only a NEW E press triggers dialogue, and not while a dialogue is active.
    e_pressed = isKeyPressed(KEY_E)
    if (e_pressed and not e_was_pressed and touched is not None
            and dialog_frames == 0 and not showing_starter):
        start_object_dialogue(touched, is_night)
    e_was_pressed = e_pressed

    # SHOW DIALOG WHILE TIMER IS RUNNING
    if dialog_frames > 0:
        textSpeech.draw()

        for s in dialog_sprites:
            s.draw()

        dialog_frames -= 1

    # Existing supernatural lines can be connected to specific hitboxes later.

    # Draw direction-aware walking or idle sprite for the current time of day.
    # Front-facing art is shared between daytime and nighttime.
    current_walk_sprites = night_walk_sprites if is_night else walk_sprites
    current_idle_sprites = night_idle_sprites if is_night else idle_sprites

    if walking:
        visible_ruby = current_walk_sprites[walk_direction][walk_frame]
    else:
        visible_ruby = current_idle_sprites[walk_direction]

    if not walking and walk_direction == "front":
        # The 60x90 front idle is centred in the same 96x96 frame.
        visible_ruby.x = ruby.x + 18
        visible_ruby.y = ruby.y + 3
    else:
        visible_ruby.x = ruby.x
        visible_ruby.y = ruby.y
    visible_ruby.draw()

    timer.tick()
