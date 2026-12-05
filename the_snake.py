from random import randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
CENTER_WIDTH = SCREEN_WIDTH // 2
CENTER_HEIGHT = SCREEN_HEIGHT // 2

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
ERROR_COLOR = (0, 0, 255)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)
pg.display.set_caption('Змейка')
clock = pg.time.Clock()

DIRECTION_MAP = {
    (LEFT, pg.K_UP): UP,
    (RIGHT, pg.K_UP): UP,
    (UP, pg.K_LEFT): LEFT,
    (DOWN, pg.K_LEFT): LEFT,
    (LEFT, pg.K_DOWN): DOWN,
    (RIGHT, pg.K_DOWN): DOWN,
    (UP, pg.K_RIGHT): RIGHT,
    (DOWN, pg.K_RIGHT): RIGHT,
}


class GameObject:
    """Базовый класс для всех игровых объектов."""

    def __init__(self, position=None, body_color=ERROR_COLOR):
        # Защита от None: если позицию не передали, ставим в центр
        if position is None:
            self.position = (CENTER_WIDTH, CENTER_HEIGHT)
        else:
            self.position = position
        self.body_color = body_color

    def draw(self):
        """Базовый метод отрисовки объектов на экране."""
        raise NotImplementedError('Метод релизуется в дочерних классах')

    def draw_cell(self, position, color=None):
        """Метод рисует прямоуголник на игровом поле."""
        if color is None:
            color = self.body_color
        x, y = position
        rect = pg.Rect(x, y, GRID_SIZE, GRID_SIZE)
        pg.draw.rect(screen, color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """Класс используется для описания объекта Apple (Яблоко)."""

    def __init__(self, snake_coordinates=None, body_color=APPLE_COLOR):
        super().__init__(None, body_color)
        self.randomize_position(snake_coordinates)

    def randomize_position(self, snake_coordinates):
        """Вычисляет случайную позицию яблока."""
        while True:
            x = randint(0, GRID_WIDTH - 1) * GRID_SIZE
            y = randint(0, GRID_HEIGHT - 1) * GRID_SIZE
            new_position = (x, y)
            if (snake_coordinates is None
                    or new_position not in snake_coordinates.positions):
                self.position = new_position
                return

    def draw(self):
        """Отрисовывает яблоко на игровой поверхности."""
        self.draw_cell(self.position)


class Snake(GameObject):
    """Класс используется для описания объекта Snake (Змейка)."""

    def __init__(self, body_color=SNAKE_COLOR):
        start_pos = (CENTER_WIDTH, CENTER_HEIGHT)
        super().__init__(start_pos, body_color)
        self.length = 1
        self.positions = [start_pos]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def move(self):
        """Вычисляет движение змейки"""
        direction_x, direction_y = self.direction
        head = self.get_head_position()
        head_x, head_y = head

        new_head_x = (head_x + direction_x * GRID_SIZE) % SCREEN_WIDTH
        new_head_y = (head_y + direction_y * GRID_SIZE) % SCREEN_HEIGHT
        new_head = (new_head_x, new_head_y)

        self.positions.insert(0, new_head)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def reset(self):
        """Сброс после столкновения."""
        start_x = (GRID_WIDTH // 2) * GRID_SIZE
        start_y = (GRID_HEIGHT // 2) * GRID_SIZE
        start_pos = (start_x, start_y)
        self.positions = [start_pos]
        self.position = start_pos
        self.length = 1
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def draw(self):
        """Отрисовывает змейку на экране."""
        head_position = self.get_head_position()
        self.draw_cell(head_position)

        if self.last:
            x, y = self.last
            rect = pg.Rect(x, y, GRID_SIZE, GRID_SIZE)
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, rect)

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def update_direction(self):
        """Метод обновления направления после нажатия на кнопку."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


def handle_keys(game_object):
    """Функция обработки действий пользователя."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        if event.type == pg.KEYDOWN:
            new_direction = DIRECTION_MAP.get(
                (game_object.direction, event.key))
            if new_direction:
                game_object.next_direction = new_direction


def main():
    """Основная логика игры."""
    pg.init()

    snake = Snake(SNAKE_COLOR)
    apple = Apple(snake, APPLE_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        head = snake.get_head_position()

        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position(snake)
        elif head in snake.positions[1:]:
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            apple.randomize_position(snake)

        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
