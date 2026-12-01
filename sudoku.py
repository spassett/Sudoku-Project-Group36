import pygame
import sys
from sudoku_generator import generate_sudoku

pygame.init()
W, H, G = 540, 600, 540
C = G // 9
scr = pygame.display.set_mode((W, H))
pygame.display.set_caption("Sudoku")
f1 = pygame.font.SysFont(None, 48)
f2 = pygame.font.SysFont(None, 36)
f3 = pygame.font.SysFont(None, 24)

state = "start"
orig = [[0] * 9 for num in range(9)]
sol = orig
grid = sol
sketch = grid
sel = None
diff_map = {"easy": 30, "medium": 40, "hard": 50}

def button(rect, txt, col=(230, 126, 34)): # draws a filled rectangle with a border
  pygame.draw.rect(scr, col, rect)
  pygame.draw.rect(scr, (110, 55, 15), rect, 4)
  t = f2.render(txt, True, (255, 255, 255))
  scr.blit(t, t.get_rect(center=rect.center))

def solve_copy(b): # returns a solved copy of board b
  g = [r[:] for r in b]
  def bt():
    for r in range(9):
      for c in range(9):
        if g[r][c] == 0:
          for n in range(1, 10):
            if n not in g[r] and all(g[i][c] != n for i in range(9)) and all(g[r // 3 * 3 + i][c // 3 * 3 + j] != n
                                                                             for i in range(3) for j in range(3)):
              g[r][c] = n
              if bt():
                return True
              g[r][c] = 0
          return False
    return True
  bt()
  return g

def new_game(d): # generates a puzzle with difficulty d
  global orig, sol, grid, sketch, sel, state
  orig = generate_sudoku(9, diff_map[d])
  sol = solve_copy(orig)
  grid = [r[:] for r in orig]
  sketch = [[0] * 9 for _ in range(9)]
  sel = None
  state = "play"

def draw(): # makes the screens
  scr.fill((245, 245, 245))
  if state == "start":
    t = f1.render("Welcome to Sudoku", True, (0, 0, 0))
    scr.blit(t, t.get_rect(center=(W // 2, 130)))
    s = f2.render("Select Game Mode:", True, (0, 0, 0))
    scr.blit(s, s.get_rect(center=(W // 2, 220)))
    for i, m in enumerate(["EASY", "MEDIUM", "HARD"]):
      button(pygame.Rect(45 + i * 160, 290, 130, 55), m)
  elif state == "play":
    for r in range(9):
      for c in range(9):
        rect = pygame.Rect(c * C, r * C, C, C)
        if orig[r][c] == 0:
          pygame.draw.rect(scr, (220, 235, 248), rect)
        if grid[r][c]:
          col = (0, 0, 0) if orig[r][c] else (40, 80, 160)
          v = f2.render(str(grid[r][c]), True, col)
          scr.blit(v, v.get_rect(center=rect.center))
        elif sketch[r][c]:
          sk = f3.render(str(sketch[r][c]), True, (110, 110, 110))
          scr.blit(sk, (c * C + 6, r * C + 4))
    for i in range(10):
      w = 3 if i % 3 == 0 else 1
      pygame.draw.line(scr, (0, 0, 0), (0, i * C), (G, i * C), w)
      pygame.draw.line(scr, (0, 0, 0), (i * C, 0), (i * C, G), w)
    if sel:
      pygame.draw.rect(scr, (220, 40, 40), pygame.Rect(sel[1] * C, sel[0] * C, C, C), 3)
    button(pygame.Rect(45, 550, 130, 40), "RESET")
    button(pygame.Rect(205, 550, 130, 40), "RESTART")
    button(pygame.Rect(365, 550, 130, 40), "EXIT")
  elif state in ("won", "over"):
    msg = "Game Won!" if state == "won" else "Game Over :("
    t = f1.render(msg, True, (0, 0, 0))
    scr.blit(t, t.get_rect(center=(W // 2, 220)))
    b_txt = "EXIT" if state == "won" else "RESTART"
    button(pygame.Rect(W // 2 - 75, 300, 150, 55), b_txt)
  pygame.display.flip()

def check_end(): # checks if it's a win or loss
  global state
  if all(grid[r][c] != 0 for r in range(9) for c in range(9)):
    state = "won" if grid == sol else "over"

def main():
  global grid, sketch, sel, state
  clk = pygame.time.Clock()
  while True:
    for ev in pygame.event.get():
      if ev.type == pygame.QUIT:
        pygame.quit()
        sys.exit()
      if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
        x, y = ev.pos
        if state == "start":
          for i, m in enumerate(["easy", "medium", "hard"]):
            if pygame.Rect(45 + i * 160, 290, 130, 55).collidepoint(x, y):
              new_game(m)
        elif state == "play":
          if y < G:
            sel = (y // C, x // C)
          elif pygame.Rect(45, 550, 130, 40).collidepoint(x, y):
            grid = [r[:] for r in orig]
            sketch = [[0] * 9 for _ in range(9)]
          elif pygame.Rect(205, 550, 130, 40).collidepoint(x, y):
            state = "start"
          elif pygame.Rect(365, 550, 130, 40).collidepoint(x, y):
            pygame.quit()
            sys.exit()
        elif state == "won" and pygame.Rect(W // 2 - 75, 300, 150, 55).collidepoint(x, y):
          pygame.quit()
          sys.exit()
        elif state == "over" and pygame.Rect(W // 2 - 75, 300, 150, 55).collidepoint(x, y):
          state = "start"
      if ev.type == pygame.KEYDOWN and state == "play" and sel:
        r, c = sel
        if ev.key == pygame.K_UP:
          sel = ((r - 1) % 9, c)
        elif ev.key == pygame.K_DOWN:
          sel = ((r + 1) % 9, c)
        elif ev.key == pygame.K_LEFT:
          sel = (r, (c - 1) % 9)
        elif ev.key == pygame.K_RIGHT:
          sel = (r, (c + 1) % 9)
        elif orig[r][c] == 0:
          if ev.unicode in "123456789":
            sketch[r][c] = int(ev.unicode)
          elif ev.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and sketch[r][c]:
            grid[r][c] = sketch[r][c]
            sketch[r][c] = 0
            check_end()
          elif ev.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
            grid[r][c] = sketch[r][c] = 0
    draw()
    clk.tick(60)

if __name__ == "__main__":
  main()