import pygame
from collections import deque
import random

# Grid settings
ROWS, COLS = 21, 21
CELL_SIZE = 30
WIDTH, HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE + 60

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
BLUE = (50, 150, 255)
GREEN = (50, 255, 100)
GREY = (200, 200, 200)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
BUTTON_COLOR = (100, 200, 100)
BUTTON_TEXT = (0, 0, 0)

# Start and goal
start = (1, 1)
goal = (ROWS-2, COLS-2)

# Generate maze


def generate_maze():
    maze = [[1 for _ in range(COLS)] for _ in range(ROWS)]

    def dfs(r, c):
        maze[r][c] = 0
        directions = [(2, 0), (-2, 0), (0, 2), (0, -2)]
        random.shuffle(directions)
        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            if 0 < nr < ROWS and 0 < nc < COLS and maze[nr][nc] == 1:
                maze[r + dr//2][c + dc//2] = 0
                dfs(nr, nc)
    dfs(start[0], start[1])
    return maze

# BFS returns shortest path and order of exploration


def bfs(maze, start, goal):
    queue = deque([start])
    visited = {start: None}
    exploration_order = []
    while queue:
        node = queue.popleft()
        exploration_order.append(node)
        if node == goal:
            break
        r, c = node
        for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            nr, nc = r+dr, c+dc
            if 0 <= nr < ROWS and 0 <= nc < COLS and maze[nr][nc] == 0:
                if (nr, nc) not in visited:
                    visited[(nr, nc)] = node
                    queue.append((nr, nc))
    # Reconstruct shortest path
    path = []
    node = goal
    while node:
        path.append(node)
        node = visited.get(node)
    path.reverse()
    return path, exploration_order


# Initialize Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze-Solving Robot: BFS + Shortest Path")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 28)

# Buttons
new_maze_button = pygame.Rect(WIDTH//4 - 50, HEIGHT-45, 100, 35)
show_process_button = pygame.Rect(3*WIDTH//4 - 50, HEIGHT-45, 150, 35)

# Initialize maze and paths
maze = generate_maze()
shortest_path, exploration_order = bfs(maze, start, goal)
show_process_flag = False
exploration_index = 0
path_index = 0

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if new_maze_button.collidepoint(event.pos):
                maze = generate_maze()
                shortest_path, exploration_order = bfs(maze, start, goal)
                exploration_index = 0
                path_index = 0
            if show_process_button.collidepoint(event.pos):
                show_process_flag = not show_process_flag
                exploration_index = 0
                path_index = 0

    screen.fill(WHITE)

    # Draw maze
    for r in range(ROWS):
        for c in range(COLS):
            rect = pygame.Rect(c*CELL_SIZE, r*CELL_SIZE, CELL_SIZE, CELL_SIZE)
            if maze[r][c] == 1:
                pygame.draw.rect(screen, BLACK, rect)
            pygame.draw.rect(screen, GREY, rect, 1)

    # Draw goal
    pygame.draw.rect(
        screen, GREEN, (goal[1]*CELL_SIZE, goal[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Show BFS exploration first
    if show_process_flag:
        for pos in exploration_order[:exploration_index]:
            pygame.draw.rect(
                screen, YELLOW, (pos[1]*CELL_SIZE, pos[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
        if exploration_index < len(exploration_order):
            exploration_index += 1
        # After exploration finishes, animate shortest path
        elif path_index < len(shortest_path):
            for pos in shortest_path[:path_index]:
                pygame.draw.rect(
                    screen, ORANGE, (pos[1]*CELL_SIZE, pos[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
            path_index += 1
    else:
        # Direct robot movement without showing BFS
        for pos in shortest_path[:path_index]:
            pygame.draw.rect(
                screen, ORANGE, (pos[1]*CELL_SIZE, pos[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))
        if path_index < len(shortest_path):
            robot_pos = shortest_path[path_index]
            path_index += 1
        else:
            robot_pos = goal
        pygame.draw.rect(
            screen, BLUE, (robot_pos[1]*CELL_SIZE, robot_pos[0]*CELL_SIZE, CELL_SIZE, CELL_SIZE))

    # Draw buttons
    pygame.draw.rect(screen, BUTTON_COLOR, new_maze_button)
    text1 = font.render("New Maze", True, BUTTON_TEXT)
    screen.blit(text1, (new_maze_button.x + 5, new_maze_button.y + 5))

    pygame.draw.rect(screen, BUTTON_COLOR, show_process_button)
    text2 = font.render("Show Process", True, BUTTON_TEXT)
    screen.blit(text2, (show_process_button.x + 5, show_process_button.y + 5))

    pygame.display.flip()
    clock.tick(15)

pygame.quit()
