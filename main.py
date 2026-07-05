from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
import random

app = Ursina(title="MiniCraft Clone", show_ursina_splash=False)
Sky()
window.borderless = False
window.size = (1280, 720)
window.color = color.rgb(135, 206, 235)
window.fullscreen = False
window.fps_counter.enabled = False

GRASS = color.rgb(90, 170, 60)
DIRT = color.rgb(140, 90, 40)
STONE = color.rgb(120, 120, 120)
TREE_GREEN = color.rgb(60, 140, 70)


selected_color = GRASS
world = {}
menu_open = False
menu_panel = None
menu_text = None


class Voxel(Button):
    def __init__(self, position=(0, 0, 0), color=GRASS):
        super().__init__(
            parent=scene,
            position=position,
            model="cube",
            origin=(0, 0, 0),
            texture="white_cube",
            color=color,
            scale=1,
            highlight_color=color.tint(0.2),
        )
        self.collider = "box"

    def input(self, key):
        if not self.hovered:
            return
        if key == "left mouse down":
            place_block(self.position + mouse.normal)
        elif key == "right mouse down":
            remove_block(self.position)


def normalize_pos(pos):
    return tuple(int(round(v)) for v in pos)


def place_block(pos, color=None):
    pos = normalize_pos(pos)
    if pos in world or pos[1] < -3:
        return
    if abs(pos[0]) > 20 or abs(pos[2]) > 20:
        return
    block = Voxel(position=pos, color=selected_color if color is None else color)
    world[pos] = block


def remove_block(pos):
    pos = normalize_pos(pos)
    block = world.pop(pos, None)
    if block is not None:
        destroy(block)


def build_terrain():
    for x in range(-8, 9):
        for z in range(-8, 9):
            height = 0
            if (x * z) % 9 == 0:
                height = 1
            if abs(x) < 3 and abs(z) < 3:
                height = 2
            for y in range(-2, height + 1):
                color = STONE if y < 0 else GRASS if y == height else DIRT
                place_block((x, y, z), color)

            if random.random() < 0.02 and height >= 1:
                trunk_y = height + 1
                for y in range(trunk_y, trunk_y + 2):
                    place_block((x, y, z), DIRT)
                for dx in range(-1, 2):
                    for dz in range(-1, 2):
                        for dy in range(2, 4):
                            if abs(dx) + abs(dz) + abs(dy - 2) <= 3:
                                place_block((x + dx, height + dy, z + dz), TREE_GREEN)


class Sky(Entity):
    def __init__(self):
        super().__init__(
            parent=scene,
            model="sphere",
            texture="sky_sun",
            scale=150,
            double_sided=True,
        )


player = FirstPersonController(position=(0, 4, 0), speed=8, jump_height=2)
player.mouse_sensitivity = (120, 120)
player.collider = BoxCollider(player, center=(0, 1, 0), size=(0.6, 2, 0.6))

Sky()
DirectionalLight(color=color.white)


instructions = Text(
    "MiniCraft Prototype\nWASD move  |  Space jump  |  Left click place  |  Right click remove\n1 = grass  |  2 = dirt  |  3 = stone",
    parent=camera.ui,
    position=(-0.65, 0.45),
    scale=1.2,
    origin=(0, 0),
    color=color.white,
)


def toggle_menu():
    global menu_open, menu_panel, menu_text

    menu_open = not menu_open

    if menu_panel is None:
        menu_panel = Entity(
            parent=camera.ui,
            model="quad",
            color=color.black66,
            scale=(0.55, 0.28),
            z=10,
        )
        menu_text = Text(
            "Pause Menu\nEsc again to quit",
            parent=camera.ui,
            position=(0, 0),
            scale=2,
            color=color.white,
            origin=(0, 0),
            z=11,
        )

    menu_panel.visible = menu_open
    menu_text.visible = menu_open

    if menu_open:
        player.enabled = False
        mouse.locked = False
    else:
        player.enabled = True
        mouse.locked = True


def input(key):
    global selected_color
    if key == "escape":
        if menu_open:
            application.quit()
        else:
            toggle_menu()
        return
    if key == "1":
        selected_color = GRASS
    elif key == "2":
        selected_color = DIRT
    elif key == "3":
        selected_color = STONE


build_terrain()
app.run()
