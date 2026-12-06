import math
import time
import pygame
import pgmenu

from pgmenu.base import Widget, RectMixin
from pgmenu.core.animation import Animate, AnimateTuple, AnimateSurface, AnimateType
from pgmenu.core.theme import resolve, resolve_kwarg
from pgmenu.vars.constants import THEME


__all__ = ["Frame"]


# TODO -> Add Scroll Lock (Mouse Middle Button)


class Frame(Widget, RectMixin):

    def __init__(self,
                 master: pygame.Surface | Widget,
                 coords: list | tuple | AnimateTuple = THEME,
                 size: list | tuple | AnimateTuple = THEME,
                 fill: tuple[int, int, int] | pygame.Surface | AnimateSurface = THEME,
                 width: int | Animate = THEME,
                 border_radius: int | Animate = THEME,
                 content_size: list | tuple | AnimateTuple = THEME,
                 fit_content: bool = THEME,
                 **kwargs):

        self.set_type(pgmenu.FRAME)

        super().__init__(**kwargs)

        self.master = master
        self.coords = resolve(coords, "coords", self.type)
        self.size = resolve(size, "size", self.type)

        self.fill = resolve(fill, "fill", self.type)
        self.width = resolve(width, "width", self.type)

        self.border_radius = resolve(border_radius, "border_radius", self.type, round(min(self.size) / 7))

        self.content_size = resolve(content_size, "content_size", self.type, self.size)
        self.fit_content = resolve(fit_content, "fit_content", self.type)

        self.scroll_offset = resolve_kwarg(kwargs, "scroll_offset", self.type)

        x, y = self.scroll_offset
        self.scroll_offset = pgmenu.animation.AnimateTuple([x, x], [y, y], duration=self.animation_duration, curve=self.animation_curve, precision=self.animation_precision)
        # Mouse wheel scroll step
        self.scroll_step = resolve_kwarg(kwargs, "scroll_step", self.type)
        # Min Max duration of scroll animation
        self.min_scroll_duration = resolve_kwarg(kwargs, "min_scroll_duration", self.type)
        self.max_scroll_duration = resolve_kwarg(kwargs, "max_scroll_duration", self.type)
        # Internal attribute for clearing up loose animations quicker
        self._animate_scroll = None

        self.widgets = []
        self._widgets_to_blit = {}

        pgmenu.widgets.add(self)

    def __setattr__(self, key, value):
        if key == "content_size" and not isinstance(value, AnimateType):
            w, h = self._make_2d(value)
            sw, sh = self._make_2d(self.size)
            value = max(w, sw), max(h, sh)

        super().__setattr__(key, value)

        if key == "content_size" and not pgmenu.vars.videoresized:
            setattr(self, "base_content_size", self.content_size.base_value
            if isinstance(self.content_size, AnimateType) else self.content_size)

    def add(self, *widgets):
        self.widgets += widgets

    def remove(self,
               *widgets):
        for widget in widgets:
            if widget in self.widgets:
                self.widgets.remove(widget)

    def blit(self, surface, coords):
        self._widgets_to_blit[surface] = coords

    def scroll_x_by(self, dx: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        self.scroll_by(dx, 0, animate)

    def scroll_y_by(self, dy: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        self.scroll_by(0, dy, animate)

    def scroll_by(self, dx: int, dy: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        self.scroll_to(self.scroll_offset.final_value[0] + dx, self.scroll_offset.final_value[1] + dy, animate)

    def scroll_x_to(self, x: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        self.scroll_to(x, self.scroll_offset.final_value[1], animate)

    def scroll_y_to(self, y: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        self.scroll_to(self.scroll_offset.final_value[0], y, animate)

    def scroll_to(self, x: int, y: int, animate: bool = THEME):
        animate = resolve(animate, "animate_scroll", self.type)

        max_x = max(self.content_size[0] - self.size[0], 0)
        max_y = max(self.content_size[1] - self.size[1], 0)
        x, y = min(max(x, 0), max_x), min(max(y, 0), max_y)

        # Already heading to (or at) this target
        if tuple(self.scroll_offset.final_value) == (x, y):
            return

        base_x, base_y = self.scroll_offset.float_tuple if animate else (x, y)

        travel = math.hypot(max_x, max_y) or 1
        duration = math.hypot(base_x - x, base_y - y) / travel
        duration = min(max(duration, self.min_scroll_duration), self.max_scroll_duration)

        self.scroll_offset = pgmenu.animation.AnimateTuple([base_x, x], [base_y, y], duration=duration, curve=self.animation_curve, precision=self.animation_precision)
        # Reset previous animation
        # A new Animate stamps start_time on its first update, so it would move ~0 this frame
        # Start its clock one frame ago instead
        start = time.time() - pgmenu.vars.dt
        for item in self.scroll_offset.items:
            item.start_time = start
            item.done = False

        # Clear up old animation
        pgmenu.animation.stop_animation(self._animate_scroll)

        self._animate_scroll = pgmenu.animation.run_animation(self.scroll_offset, pgmenu.FORWARD)

    def draw(self):
        super().draw()

        self.surface = pgmenu.draw.aarect(None, self.fill, (0, 0, *self.size.int_tuple), self.width, self.border_radius,
                                          self.border_top_left_radius, self.border_top_right_radius, self.border_bottom_left_radius, self.border_bottom_right_radius,
                                          self.antialiasing, self.transparency, self.aa_strength, inner_fill=self.inner_fill,
                                          inner_transparency=self.inner_transparency, inner_aa_strength=self.inner_aa_strength, inner_antialiasing=self.inner_antialiasing)

        self.draw_widgets()

        self.blit_to_master()

    # FIXME -> Performance issue: all widgets, in content_size or not, get drawn to the surface
    def draw_widgets(self):
        # sorted() is stable, so creation order is kept and scrollbars end up last (on top)
        children = sorted((w for w in self.widgets if w.state != pgmenu.HIDDEN),
                          key=lambda w: isinstance(w, pgmenu.widgets.Scrollbar))

        for widget in children:
            widget.draw()  # nested frames recurse here, before this frame flushes

        # Reset content size
        if self.fit_content:
            self.content_size = self.size
            sx, sy = self.scroll_offset.float_tuple

        for surface, coords in self._widgets_to_blit.items():
            # Set content_size to max placement + size of all the widgets
            if self.fit_content:
                w, h = surface.get_size()
                self.content_size = (max(self.content_size[0], coords[0] + sx + w),
                                     max(self.content_size[1], coords[1] + sy + h))

            self.surface.blit(surface, coords)

        self._widgets_to_blit.clear()

    def update(self, event):
        if self.state == pgmenu.HOVERED or self.state == pgmenu.ACTIVE:
            # FIXME --> Hopefully temporary solution to deactivated active widgets, especially textarea
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == pygame.BUTTON_LEFT:
                if pgmenu.vars.active_widget is not None:
                    pgmenu.vars.active_widget.set_state(pgmenu.NORMAL)

            if pgmenu.vars.active_widget is not None:
                return

            if event.type == pygame.MOUSEWHEEL:
                if not pygame.key.get_pressed()[pygame.K_LCTRL]:

                    scroll_travel_x = max(min(event.precise_x * self.scroll_step, self.scroll_step), -1 * self.scroll_step)
                    scroll_travel_y = max(min(event.precise_y * -1 * self.scroll_step, self.scroll_step), -1 * self.scroll_step)

                    # Left Shift inverts x,y movement between themselves -> x becomes y and y becomes x
                    if pygame.key.get_pressed()[pygame.K_LSHIFT]:
                        scroll_travel_x, scroll_travel_y = scroll_travel_y, scroll_travel_x

                    self.scroll_by(scroll_travel_x, scroll_travel_y, animate=True)

            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_DOWN:
                    self.scroll_by(0, 1 * self.scroll_step, animate=True)

                if event.key == pygame.K_UP:
                    self.scroll_by(0, -1 * self.scroll_step, animate=True)

                if event.key == pygame.K_LEFT:
                    self.scroll_by(-1 * self.scroll_step, 0, animate=True)

                if event.key == pygame.K_RIGHT:
                    self.scroll_by(1 * self.scroll_step, 0, animate=True)

                if event.key == pygame.K_HOME:
                    self.scroll_to(0, 0, animate=True)

                if event.key == pygame.K_END:
                    self.scroll_to(0, self.content_size[1], animate=True)

                if event.key == pygame.K_PAGEDOWN:
                    self.scroll_by(0, self.size[1], animate=True)

                if event.key == pygame.K_PAGEUP:
                    self.scroll_by(0, -1*self.size[1], animate=True)


    def resize(self, w: int, h: int):
        self._resize_border_radii(w, h)

        self.size = w, h

        factor = min(w / self.base_size[0], h / self.base_size[1])

        # TODO -> Check that this is indeed correct content_size resizing
        self.content_size = round(self.base_content_size[0] * factor), round(self.base_content_size[1] * factor)