import random
import time
from pathlib import Path
import pygame
DIFFICULTIES = {
    1: (0.5, 3.0, 1, 2),
    3: (0.25, 0.50, 1, 2),
    4: (0.50, 1, 3, 5),
    5: (0.25, 0.50, 2, 5),
    7: (0, 0.25, 0, 6),
}
MENU_TEXT = """Prowadzący:
Dzień dobry, Panie. Nazywam się tak, jak tylko twój kaprys zapragnie.
Jestem Ci bezbrzeżnie wdzięczny, bowiem dzięki Tobie przypadł mi niezwykły zaszczyt
bycia przez moment prowadzącym tej gry, a co za tym idzie — istnienia. Dziękuję.
Pozwól mi ukoić na chwilę dręczącą Twój umysł nudę. Po prostu podaj cyfrę,
przy której stoi poziom trudności, który uśmiecha się do Ciebie najszerzej.
Oto poziomy trudności w naszym głównym menu:
1. Igraszka — nawet politycy by sobie poradzili.
3. Casual — minimalnie zaostrzony dla satysfakcji.
4. Standard — może być potrzebne kilka podejść, ale powinno Ci się udać.
5. Zaawansowany — dość trudny dla tych, którzy standardem się już znudzili.
7. Extremum — prawie nie da się przejść.
8. Custom — samemu ustalasz ustawienia."""
def read_number(prompt: str) -> int:
    while True:
        value = input(prompt).strip()
        try:
            number = float(value)
        except ValueError:
            print("Franciszek G.M.: To nie pentesty.")
            continue
        if number >= 0:
            return number
        print("Franciszek G.M.: To nie pentesty.")
def set_difficulty() -> tuple[float, float, int, int]:
    while True:
        difficulty_level = read_number("Ty: ")

        if difficulty_level in DIFFICULTIES:
            return DIFFICULTIES[difficulty_level]

        if difficulty_level == 2:
            print("Franciszek G.M.: Co ty odwalasz?")
            return 6, 20, 12, 18

        if difficulty_level == 6:
            print("Franciszek G.M.: Bracie, jesteś ugotowany.")
            return 0.0, 0.0, 6, 8

        if difficulty_level == 8:
            print(
                    "Prowadzący: Jak sobie życzysz. "
                    "Wybierz minimalny czas między atakami (w klatkach)."
                )
            min_time = read_number("Ty: ")
            print("Prowadzący: A maksymalny?")
            max_time = read_number("Ty: ")
            print("Prowadzący: Minimalna wielkość ataku?")
            min_wave = read_number("Ty: ")
            print("Prowadzący: I maksymalna wielkość ataku to?")
            max_wave = read_number("Ty: ")
            if min_time > max_time or min_wave > max_wave:
                print("Franciszek G.M.: To nie pentesty.")
                continue
            return min_time, max_time, min_wave, max_wave

        print("Franciszek G.M.: To nie pentesty.")
print(MENU_TEXT)
(
    min_spare_time,
    max_spare_time,
    min_wave_size,
    max_wave_size,
) = set_difficulty()
pygame.init()
WINDOW_WIDTH = 1152
WINDOW_HEIGHT = 768
RENDER_WIDTH = 288
RENDER_HEIGHT = 192
FPS = 60
window = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Battle Box")
render_surface = pygame.Surface((RENDER_WIDTH, RENDER_HEIGHT))
clock = pygame.time.Clock()
class BattleBox:
    def __init__(self) -> None:
        self.size = 72
        self.rectangle = pygame.Rect(
            RENDER_WIDTH // 2 - self.size // 2,
            RENDER_HEIGHT // 2 - self.size // 2,
            self.size,
            self.size,
        )
        self.colour = (225, 128, 0)
    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.colour, self.rectangle, 1)
class Link:
    def __init__(self, battle_box: BattleBox) -> None:
        self.size = 4
        self.position = pygame.Vector2(
            battle_box.rectangle.centerx - self.size / 2,
            battle_box.rectangle.centery - self.size / 2,
        )
        self.rectangle = pygame.Rect(
            round(self.position.x),
            round(self.position.y),
            self.size,
            self.size,
        )
        self.colour = (0, 0, 255)
        self.speed = 60
        self.top_wall = battle_box.rectangle.top + 1
        self.bottom_wall = battle_box.rectangle.bottom - self.size - 1
        self.left_wall = battle_box.rectangle.left + 1
        self.right_wall = battle_box.rectangle.right - self.size - 1
    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.colour, self.rectangle, 0)
    def movement(self, dt: float) -> None:
        keys = pygame.key.get_pressed()
        direction = pygame.Vector2(
            keys[pygame.K_d] - keys[pygame.K_a],
            keys[pygame.K_s] - keys[pygame.K_w],
        )
        if direction.length_squared() > 0:
            direction = direction.normalize()
        self.position += direction * self.speed * dt
        self.position.x = max(self.left_wall, min(self.position.x, self.right_wall))
        self.position.y = max(self.top_wall, min(self.position.y, self.bottom_wall))
        self.rectangle.topleft = (round(self.position.x), round(self.position.y))
class Bullet:
    def __init__(self, target: Link) -> None:
        self.speed = random.randint(30, 120)
        self.size = random.randint(2, 6)
        self.colour = (255, 255, 255)
        self.side = random.choice(("top", "left", "right", "bottom"))
        self.position = pygame.Vector2()
        half_size = round(self.size / 2)
        match self.side:
            case "top":
                self.position.x = random.randint(
                    round(target.left_wall - half_size),
                    round(target.right_wall - half_size),
                )
                self.position.y = -self.size
            case "left":
                self.position.y = random.randint(
                    round(target.top_wall - half_size),
                    round(target.bottom_wall - half_size),
                )
                self.position.x = -self.size
            case "right":
                self.position.y = random.randint(
                    round(target.top_wall - half_size),
                    round(target.bottom_wall - half_size),
                )
                self.position.x = RENDER_WIDTH
            case "bottom":
                self.position.x = random.randint(
                    round(target.left_wall - half_size),
                    round(target.right_wall - half_size),
                )
                self.position.y = RENDER_HEIGHT
        self.rectangle = pygame.Rect(
            round(self.position.x),
            round(self.position.y),
            self.size,
            self.size,
        )
    def draw(self, surface: pygame.Surface) -> None:
        pygame.draw.rect(surface, self.colour, self.rectangle, 0)
    def move(self, dt: float) -> None:
        match self.side:
            case "top":
                self.position.y += self.speed * dt
            case "left":
                self.position.x += self.speed * dt
            case "right":
                self.position.x -= self.speed * dt
            case "bottom":
                self.position.y -= self.speed * dt
        self.rectangle.topleft = (round(self.position.x), round(self.position.y))
    def is_offscreen(self) -> bool:
        margin = self.size + 6
        return (
            self.position.x > RENDER_WIDTH + margin
            or self.position.x < -margin
            or self.position.y > RENDER_HEIGHT + margin
            or self.position.y < -margin
        )
def load_image(path: Path) -> pygame.Surface | None:
    try:
        return pygame.image.load(path).convert()
    except (FileNotFoundError, pygame.error) as error:
        print(f"Nie udało się wczytać obrazu {path.name}: {error}")
        return None
def play_music(path: Path, loops: int = 0) -> bool:
    try:
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(loops)
        return True
    except (FileNotFoundError, pygame.error) as error:
        print(f"Nie udało się odtworzyć pliku {path.name}: {error}")
        return False
base_dir = Path(__file__).resolve().parent
battle_box = BattleBox()
link = Link(battle_box)
bullets: list[Bullet] = []
timer = 6
scene = True
blinker = 0
blink = 0.5
bossbar = 90
intro_started = play_music(base_dir / "zjem-tfojom-dusze.wav")
if not intro_started:
    scene = False
    play_music(base_dir / "toby-fox---big-shot.ogg", loops=-1)
running = True
while running:
    dt = clock.tick(FPS) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False
    if scene:
        if not pygame.mixer.music.get_busy():
            play_music(base_dir / "toby-fox---big-shot.ogg", loops=-1)
            scene = False
    else:
        render_surface.fill((0, 0, 0))
        blinker -= dt
        if blinker <= 0:
            blink -= dt
            if blink <= 0:
                blinker = 1.4
                blink = 0.5
            else:
                render_surface.fill((100, 0, 0))
        battle_box.draw(render_surface)
        bossbar -= dt
        if bossbar <= 0:
            running = False
            play_music(base_dir / "oh-co-za-bol.wav", loops=0)
            while pygame.mixer.music.get_busy():
                pass
            print("Prowadzący: Brawo, Panie! Wygrałeś!")
            print("Franciszek G.M.: Dzięki za przejście mojej gry.")
        for bullet in bullets:
            bullet.move(dt)
        bullets = [bullet for bullet in bullets if not bullet.is_offscreen()]
        for bullet in bullets:
            bullet.draw(render_surface)
        timer -= dt
        if timer <= 0:
            wave_size = random.randint(min_wave_size, max_wave_size)
            bullets.extend(Bullet(link) for _ in range(wave_size))
            timer = random.uniform(min_spare_time, max_spare_time)
        link.movement(dt)
        link.draw(render_surface)
        if any(link.rectangle.colliderect(bullet.rectangle) for bullet in bullets):
            running = False
            play_music(base_dir / "muha-ha-ha-ha-ha-hwa.wav", loops=0)
            print("Prowadzący: Nawet tobie się zdarza. Nie łam się, Panie.")
            while pygame.mixer.music.get_busy():
                pass
    scaled_surface = pygame.transform.scale(
        render_surface,
        (WINDOW_WIDTH, WINDOW_HEIGHT),
    )
    window.blit(scaled_surface, (0, 0))
    pygame.display.flip()
pygame.quit()
