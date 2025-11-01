import random
import keyboard
import time


chunks = {}

print("Loading...")
time.sleep(1)
def clear_chunk_except_question_or_shard(px, py):
    cx, lx = divmod(px, 16)
    cy, ly = divmod(py, 16)

    if (cx, cy) not in chunks:
        return

    chunk = chunks[(cx, cy)]
    for y in range(16):
        for x in range(16):
            if chunk[y][x] not in ["?", "X"]:
                chunk[y][x] = " "


def teleport_player():
    while True:
        # Pick a random tile in loaded chunks (or a bigger range)
        new_x = random.randint(-100, 100)
        new_y = random.randint(-100, 100)
        if get_block(new_x, new_y) != "#":  # Make sure it’s empty
            return new_x, new_y


def generate_chunk(cx, cy):
    # Step 1: normal walls/empty
    chunk = [[random.choice([' ', '#']) for _ in range(16)] for _ in range(16)]
    
    # Step 2: smoothing
    for y in range(1, 15):
        for x in range(1, 15):
            walls = sum(chunk[yy][xx] == '#' for yy in range(y-1, y+2) for xx in range(x-1, x+2))
            chunk[y][x] = '#' if walls > 4 else ' '
    
    # Step 3: place "?" with 1-in-6 chance
    if random.randint(1, 6) == 1:
        empty_tiles = [(x, y) for y in range(16) for x in range(16) if chunk[y][x] == ' ']
        if empty_tiles:
            tx, ty = random.choice(empty_tiles)
            chunk[ty][tx] = '?'

    if random.randint(1, 10) == 1:
        empty_tiles = [(x, y) for y in range(16) for x in range(16) if chunk[y][x] == ' ']
        if empty_tiles:
            ox, oy = random.choice(empty_tiles)
            chunk[oy][ox] = 'O'
            # Also place 2 '?'s nearby
            neighbors = [(ox+dx, oy+dy) for dx in range(-1,2) for dy in range(-1,2) 
                         if 0<=ox+dx<16 and 0<=oy+dy<16 and chunk[oy+dy][ox+dx]==' ']
            if neighbors:
                qx, qy = random.choice(neighbors)
                chunk[qy][qx] = '?'
        empty_tiles = [(x, y) for y in range(16) for x in range(16) if chunk[y][x] == ' ']
        if empty_tiles:
            ox, oy = random.choice(empty_tiles)
            chunk[oy][ox] = 'O'
            # Also place 2 '?'s nearby
            neighbors = [(ox+dx, oy+dy) for dx in range(-1,2) for dy in range(-1,2) 
                         if 0<=ox+dx<16 and 0<=oy+dy<16 and chunk[oy+dy][ox+dx]==' ']
            if neighbors:
                qx, qy = random.choice(neighbors)
                chunk[qy][qx] = '?'
    # Step 4: place "X" with 1-in-15 chance
    if random.randint(1, 15) == 1:
        empty_tiles = [(x, y) for y in range(16) for x in range(16) if chunk[y][x] == ' ']
        if empty_tiles:
            tx, ty = random.choice(empty_tiles)
            chunk[ty][tx] = 'X'

    
    return chunk



def get_block(x, y):
    cx, lx = divmod(x, 16)
    cy, ly = divmod(y, 16)
    if (cx, cy) not in chunks:
        chunks[(cx, cy)] = generate_chunk(cx, cy)
    return chunks[(cx, cy)][ly][lx]

def display(px, py):
    print("\033c")
    for y in range(py-5, py+5):
        row = ""
        for x in range(px-10, px+10):
            row += "@" if (x, y) == (px, py) else get_block(x, y)
        print(row)

player_x, player_y = 0, 0
score = 0
last_x, last_y = player_x, player_y

print("\033c")
print("Loaded! Press Enter to start.")
while not keyboard.is_pressed("Enter"):
    time.sleep(0.01)
display(player_x, player_y)
print("Score:",score)
last_x, last_y = player_x, player_y

while True:
    time.sleep(0.05)
    new_x, new_y = player_x, player_y

    if keyboard.is_pressed("w"): new_y -= 1
    if keyboard.is_pressed("s"): new_y += 1
    if keyboard.is_pressed("a"): new_x -= 1
    if keyboard.is_pressed("d"): new_x += 1
    if keyboard.is_pressed("q"): break

    if get_block(new_x, new_y) != "#":
        player_x, player_y = new_x, new_y
    if get_block(new_x, new_y) == "?":
        player_x, player_y = teleport_player()
    if get_block(new_x, new_y) == "O":
        player_x, player_y = new_x, new_y
        clear_chunk_except_question_or_shard(player_x, player_y)
    if get_block(new_x, new_y) == "X":
        player_x, player_y = new_x, new_y
        cx, lx = divmod(new_x, 16)
        cy, ly = divmod(new_y, 16)

        if (cx, cy) in chunks:
            chunks[(cx, cy)][ly][lx] = " "  # remove the shard from the chunk

        score += 1

    # Only redraw if the player moved
    if (player_x, player_y) != (last_x, last_y):
        display(player_x, player_y)
        print("Score:",score)
        last_x, last_y = player_x, player_y
