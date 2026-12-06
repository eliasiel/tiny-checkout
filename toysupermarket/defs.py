import FreeSimpleGUI as sg
from toysupermarket.config import VOICE_DIR as _VOICE_DIR


WINDOW_TITLE = "Cart Management System"
WINDOW_SIZE = sg.Window.get_screen_size()  # Set dynamically to current screen size
TABLE_HEADINGS = ["Product", "Price"]
TABLE_KEY = "-TABLE-"
TABLE_COL_WIDTHS = [10, 10]
TABLE_FONT = ("Helvetica", 32)
TABLE_ROW_HEIGHT = 65
TABLE_NUM_ROWS = 20
TABLE_BG_COLOR = "white"
SUBTOTAL_KEY = "-SUBTOTAL-"
SUBTOTAL_FONT = ("Helvetica", 22, "bold")
SUBTOTAL_SIZE = (20, 1)
SUBTOTAL_BG_COLOR = "#FFFFFF"
BUTTON_FONT = ("Noto Color Emoji", 32, "bold")
BUTTON_SIZE = (12, 2)
MAIN_EXIT_KEY = "-EXIT-"
POPUP_EXIT_KEY = "-POPUP_EXIT-"
CHECKOUT_KEY = "-CHECKOUT-"
ADD_MANUAL_KEY = "-ADD_MANUAL-"
REMOVE_ITEM_KEY = "-REMOVE_ITEM-"
THEME_COLOR = "DarkPurple"
VOICE_DIR = str(_VOICE_DIR)
EMOJI_FONT = ("Noto Color Emoji", 32, "bold")


sg.theme(THEME_COLOR)  # Set a theme for the GUI

KEYPAD_MAP = {
    "KP_End:87": "1",
    "KP_Down:88": "2",
    "KP_Next:89": "3",
    "KP_Left:83": "4",
    "KP_Begin:84": "5",
    "KP_Right:85": "6",
    "KP_Home:79": "7",
    "KP_Up:80": "8",
    "KP_Prior:81": "9",
    "KP_Insert:90": "0",
    "KP_Delete:91": ".",
    "KP_Enter:104": "Enter"
}
