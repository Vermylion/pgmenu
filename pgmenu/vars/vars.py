from pgmenu.core.cache import Cache


__all__ = [
    "_first_update_call",
    "widgets",
    "widgets_draw_order",
    "running_animations",
    "cache",
    "cache_size",
    "Theme",
    "AnimationTheme",
    "widget_cursor",
    "user_cursor",
    "base_window_size",
    "videoresized",
    "fs_window_size",
    "mouse_x",
    "mouse_y",
    "current_menu_showed",
    "kb_selected_widget",
    "active_widget",
    "dt",
    "_last_update_time"
]


# First update call to init necessary pygame processes once
_first_update_call = False
# All widgets created during runtime
widgets = []
# Finer control over functions that need widgets
widgets_draw_order = []
# Animations to run after a single call
running_animations = []
# Global cache
cache = {
    "aarect": Cache(),
    "aarect_corner": Cache(),
    "text": Cache(),
    "text_lines": Cache(),
    "font": Cache(),
    "surface": Cache(),
    "rect": Cache()
}
# Global individual cache size
cache_size = {
    "aarect": 1000,
    "aarect_corner": 100,
    "text": 50,
    "text_lines": 1000,
    "font": 100,
    "surface": 1000,
    "rect": 1000
}

# Formatted later in lib
Theme = None
AnimationTheme = None
# Cursor vars
widget_cursor = None
user_cursor = None
# Var to save base window size for responsive resize
base_window_size = None
# Hacky solution for resetting prev_window_size
videoresized = False
# For fullscreen project, need closed off var
fs_window_size = None
# Cached mouse x, y positions, so pygame.mouse.get_pos() is not called multiple times
mouse_x, mouse_y = 0, 0
# For Menu module, to remember which menu is shown
current_menu_showed = None
# Current SELECTED widget
kb_selected_widget = None
# Current ACTIVE widget
active_widget = None
# Have built in delta time
dt = 1  / 60 # Placeholder value
_last_update_time = None
