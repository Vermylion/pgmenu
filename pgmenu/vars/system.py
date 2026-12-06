# Collection of important variables that can impact the functioning of the library
# Meant to be accessed, and modified if need be, by the user
import pygame


# Only import constants
__all__ = [name for name in dir() if name.isupper()]


# Whether active or hovered widgets are drawn on top
WIDGET_DRAW_PRIORITY = True
# Key (or None) to be used for keyboard widget selection
KB_SELECTION = pygame.K_TAB
# Library's base widget types
# FIXME -> Keep it dynamically set in widget.set_type()? If so, should the name change to lowercase?
WIDGET_TYPES = set() # ("label", "surface", "frame", "button", "checkbox", "radiobutton", "toggleswitch", "scrollbar", "textarea")
# Key press down repeat timings (in ms)
KEY_REPEAT_DELAY = 400
KEY_REPEAT_INTERVAL = 50
# Delay for double click
DOUBLE_CLICK_DELAY = 300
