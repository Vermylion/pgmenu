import pygame
import pgmenu

window = pgmenu.simple.PgmenuWindow((1080, 720))
window.fps = 1000
screen = window.screen

size = (900, 600)

textarea = pgmenu.widgets.TextArea(screen, pgmenu.position.center_coords(size, (0, 0, *screen.get_size())), size, margin=25, text="", animation_precision=0, wrap_text=True)
scrollbar_x = pgmenu.widgets.Scrollbar(textarea, pgmenu.BOTTOM)
scrollbar_y = pgmenu.widgets.Scrollbar(textarea, pgmenu.RIGHT)

def cache_mb(c):
    return sum(s.get_width() * s.get_height() * s.get_bytesize()
               for s in c.values() if isinstance(s, pygame.Surface)) / 2 ** 20

def loop():
    pgmenu.text.write(screen, (20, 20), str(round(window.clock.get_fps())))

    # print({k: (len(c), round(cache_mb(c))) for k, c in pgmenu.vars.cache.items()})

window.loop(loop)
