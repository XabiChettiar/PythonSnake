"""A modern, keyboard-friendly Snake game built with pygame."""

from __future__ import annotations

import random
from collections import deque

import pygame


WINDOW_SIZE = (960, 720)
BOARD_RECT = pygame.Rect(48, 112, 864, 560)
CELL_SIZE = 28
GRID_SIZE = (BOARD_RECT.width // CELL_SIZE, BOARD_RECT.height // CELL_SIZE)
TICK_RATE = 9.5

BACKGROUND = (12, 16, 27)
PANEL = (21, 27, 43)
GRID = (28, 37, 57)
TEXT = (235, 241, 251)
MUTED = (145, 158, 182)
ACCENT = (89, 230, 172)
ACCENT_DARK = (45, 145, 112)
FOOD = (255, 112, 119)


def cell_rect(cell: tuple[int, int]) -> pygame.Rect:
	return pygame.Rect(
		BOARD_RECT.left + cell[0] * CELL_SIZE,
		BOARD_RECT.top + cell[1] * CELL_SIZE,
		CELL_SIZE,
		CELL_SIZE,
	)


class SnakeGame:
	def __init__(self) -> None:
		self.rng = random.Random()
		self.snake: list[tuple[int, int]] = []
		self.direction = (1, 0)
		self.next_directions: deque[tuple[int, int]] = deque(maxlen=2)
		self.food = (0, 0)
		self.score = 0
		self.best_score = 0
		self.state = "ready"
		self.reset()

	def reset(self) -> None:
		center = (GRID_SIZE[0] // 2, GRID_SIZE[1] // 2)
		self.snake = [center, (center[0] - 1, center[1]), (center[0] - 2, center[1])]
		self.direction = (1, 0)
		self.next_directions.clear()
		self.score = 0
		self.food = self.spawn_food()
		self.state = "ready"

	def spawn_food(self) -> tuple[int, int]:
		occupied = set(self.snake)
		available = [
			(x, y)
			for y in range(GRID_SIZE[1])
			for x in range(GRID_SIZE[0])
			if (x, y) not in occupied
		]
		return self.rng.choice(available)

	def queue_direction(self, direction: tuple[int, int]) -> None:
		current = self.next_directions[-1] if self.next_directions else self.direction
		if direction[0] + current[0] == 0 and direction[1] + current[1] == 0:
			return
		self.next_directions.append(direction)
		if self.state == "ready":
			self.state = "playing"

	def update(self) -> None:
		if self.state != "playing":
			return
		if self.next_directions:
			self.direction = self.next_directions.popleft()

		head_x, head_y = self.snake[0]
		dx, dy = self.direction
		new_head = (head_x + dx, head_y + dy)
		hits_wall = not (0 <= new_head[0] < GRID_SIZE[0] and 0 <= new_head[1] < GRID_SIZE[1])
		grows = new_head == self.food
		body_to_check = self.snake if grows else self.snake[:-1]
		if hits_wall or new_head in body_to_check:
			self.best_score = max(self.best_score, self.score)
			self.state = "game_over"
			return

		self.snake.insert(0, new_head)
		if grows:
			self.score += 1
			self.best_score = max(self.best_score, self.score)
			self.food = self.spawn_food()
		else:
			self.snake.pop()

	def draw(self, screen: pygame.Surface, fonts: dict[str, pygame.font.Font]) -> None:
		screen.fill(BACKGROUND)
		pygame.draw.rect(screen, PANEL, (0, 0, WINDOW_SIZE[0], 88))
		title = fonts["title"].render("SNAKE", True, TEXT)
		screen.blit(title, (48, 25))
		self.draw_stat(screen, fonts, "SCORE", str(self.score), 610)
		self.draw_stat(screen, fonts, "BEST", str(self.best_score), 790)

		pygame.draw.rect(screen, PANEL, BOARD_RECT, border_radius=8)
		for x in range(GRID_SIZE[0] + 1):
			start = (BOARD_RECT.left + x * CELL_SIZE, BOARD_RECT.top)
			end = (start[0], BOARD_RECT.bottom)
			pygame.draw.line(screen, GRID, start, end, 1)
		for y in range(GRID_SIZE[1] + 1):
			start = (BOARD_RECT.left, BOARD_RECT.top + y * CELL_SIZE)
			end = (BOARD_RECT.right, start[1])
			pygame.draw.line(screen, GRID, start, end, 1)

		food_box = cell_rect(self.food).inflate(-8, -8)
		pygame.draw.rect(screen, FOOD, food_box, border_radius=8)
		pygame.draw.rect(screen, (255, 178, 153), food_box.inflate(-8, -8), border_radius=4)

		for index, segment in enumerate(reversed(self.snake)):
			box = cell_rect(segment).inflate(-3, -3)
			color = ACCENT_DARK if index else ACCENT
			pygame.draw.rect(screen, color, box, border_radius=7)
		head = cell_rect(self.snake[0]).inflate(-3, -3)
		pygame.draw.rect(screen, ACCENT, head, border_radius=7)
		eye_color = (10, 42, 38)
		eye_x = head.centerx + self.direction[0] * 5
		eye_y = head.centery + self.direction[1] * 5
		pygame.draw.circle(screen, eye_color, (eye_x - self.direction[1] * 4, eye_y + self.direction[0] * 4), 2)
		pygame.draw.circle(screen, eye_color, (eye_x + self.direction[1] * 4, eye_y - self.direction[0] * 4), 2)

		hint = "ARROW KEYS / WASD  •  P PAUSE  •  R RESTART  •  ESC QUIT"
		screen.blit(fonts["small"].render(hint, True, MUTED), (48, 686))
		if self.state in {"ready", "paused", "game_over"}:
			self.draw_overlay(screen, fonts)

	@staticmethod
	def draw_stat(screen: pygame.Surface, fonts: dict[str, pygame.font.Font], label: str, value: str, x: int) -> None:
		screen.blit(fonts["small"].render(label, True, MUTED), (x, 21))
		screen.blit(fonts["score"].render(value, True, TEXT), (x, 38))

	def draw_overlay(self, screen: pygame.Surface, fonts: dict[str, pygame.font.Font]) -> None:
		shade = pygame.Surface(BOARD_RECT.size, pygame.SRCALPHA)
		shade.fill((8, 11, 20, 190))
		screen.blit(shade, BOARD_RECT.topleft)
		if self.state == "ready":
			heading, subheading = "READY?", "Press an arrow key or WASD to start"
		elif self.state == "paused":
			heading, subheading = "PAUSED", "Press P to keep going"
		else:
			heading, subheading = "GAME OVER", f"Score {self.score}  •  Press R to try again"
		heading_surface = fonts["heading"].render(heading, True, TEXT)
		subheading_surface = fonts["body"].render(subheading, True, MUTED)
		center_x = BOARD_RECT.centerx
		screen.blit(heading_surface, heading_surface.get_rect(center=(center_x, BOARD_RECT.centery - 18)))
		screen.blit(subheading_surface, subheading_surface.get_rect(center=(center_x, BOARD_RECT.centery + 26)))


def create_fonts() -> dict[str, pygame.font.Font]:
	return {
		"title": pygame.font.SysFont("bahnschrift", 32, bold=True),
		"heading": pygame.font.SysFont("bahnschrift", 42, bold=True),
		"score": pygame.font.SysFont("bahnschrift", 24, bold=True),
		"body": pygame.font.SysFont("segoeui", 18),
		"small": pygame.font.SysFont("segoeui", 13),
	}


def main() -> None:
	pygame.init()
	pygame.display.set_caption("Snake")
	screen = pygame.display.set_mode(WINDOW_SIZE)
	clock = pygame.time.Clock()
	fonts = create_fonts()
	game = SnakeGame()
	running = True
	accumulator = 0.0
	step = 1.0 / TICK_RATE

	key_directions = {
		pygame.K_UP: (0, -1),
		pygame.K_w: (0, -1),
		pygame.K_DOWN: (0, 1),
		pygame.K_s: (0, 1),
		pygame.K_LEFT: (-1, 0),
		pygame.K_a: (-1, 0),
		pygame.K_RIGHT: (1, 0),
		pygame.K_d: (1, 0),
	}
	while running:
		elapsed = min(clock.tick(120) / 1000.0, 0.1)
		accumulator += elapsed
		for event in pygame.event.get():
			if event.type == pygame.QUIT:
				running = False
			elif event.type == pygame.KEYDOWN:
				if event.key == pygame.K_ESCAPE:
					running = False
				elif event.key in key_directions:
					game.queue_direction(key_directions[event.key])
				elif event.key == pygame.K_p and game.state in {"playing", "paused"}:
					game.state = "paused" if game.state == "playing" else "playing"
				elif event.key == pygame.K_r:
					game.reset()
		while accumulator >= step:
			game.update()
			accumulator -= step
		game.draw(screen, fonts)
		pygame.display.flip()
	pygame.quit()


if __name__ == "__main__":
	main()
