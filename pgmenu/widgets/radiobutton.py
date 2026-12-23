import pygame
import pgmenu

from pgmenu.base import Widget, ToggleWidget
from pgmenu.core.animation import Animate, AnimateTuple, AnimateSurface, AnimateType
from pgmenu.core.theme import resolve, resolve_kwarg
from pgmenu.vars.constants import THEME


__all__ = ["Radiobutton", "RadioGroup"]


class Radiobutton(ToggleWidget):

    def __init__(self,
                 master: pygame.Surface | Widget,
                 coords: list | tuple | AnimateTuple = THEME,
                 size: int | list | tuple | Animate | AnimateTuple = THEME,
                 fill: tuple[int, int, int] | AnimateTuple | pygame.Surface | AnimateSurface = THEME,
                 text: str | None = THEME,
                 text_color: tuple[int, int, int] | AnimateTuple = THEME,
                 dot_fill: tuple[int, int, int] | AnimateTuple = THEME,
                 margin: int | Animate = THEME,
                 width: int | Animate = THEME,
                 border_radius: int | Animate = THEME,
                 selected: bool = THEME,
                 **kwargs):

        self.set_type(pgmenu.RADIOBUTTON)

        super().__init__(master, coords, size, fill, text, text_color, margin, width, border_radius, selected,
                         _on_attr="selected", _indicator_prefix="dot_",
                         **kwargs)

        self.dot_fill = resolve(dot_fill, "dot_fill", self.type)

        self.selected = resolve(selected, "selected", self.type)
        self.group = None

        self.dot_base_transparency = resolve_kwarg(kwargs, "dot_base_transparency", self.type)
        # Setting base custom animation
        if not isinstance(kwargs.get("dot_transparency"), AnimateType):
            self.dot_transparency = pgmenu.animation.Animate(self.dot_base_transparency, self.dot_transparency, self.animation_duration, self.animation_curve, self.animation_precision)
        
    def select(self):
        self.selected = True
        self.on_select()
        # FIXME -> animation_on_select or _on_deselect might not have self.dot_transparency for done check
        pgmenu.animation.run_callable(self.animation_on_select, done=lambda: self.dot_transparency.done)

        if self.group:
            self.group.select(self)
        
    def deselect(self):
        self.selected = False
        self.on_deselect()
        # FIXME -> animation_on_select or _on_deselect might not have self.dot_transparency for done check
        pgmenu.animation.run_callable(self.animation_on_deselect, done=lambda: self.dot_transparency.done)

        if self.group:
            self.group.deselect(self)

    def toggle(self):
        self.select() if not self.selected else self.deselect()

    def set_group(self, group):
        self.group = group

    def remove_group(self):
        self.group = None


class RadioGroup:

    def __init__(self, *widgets: Radiobutton):
        self.widgets = []
        self.add(*widgets)

        self.selected_widget = None

    def add(self, *widgets: Radiobutton,):
        for widget in widgets:
            if isinstance(widget, Radiobutton):
                self.widgets.append(widget)
                widget.set_group(self)

    def remove(self, *widgets: Radiobutton,):
        for widget in widgets:
            if widget in self.widgets:
                self.widgets.remove(widget)

    def select(self, widget: Radiobutton):
        if not widget in self.widgets:
            return

        if self.selected_widget is None:
            self.selected_widget = widget

        else:
            self.selected_widget.deselect()

        self.selected_widget = widget

    def deselect(self, widget: Radiobutton):
        if widget == self.selected_widget:
            self.selected_widget = None

    def get_selected(self):
        return self.selected_widget