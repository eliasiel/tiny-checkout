
import FreeSimpleGUI as sg
from toysupermarket.products import Products
from toysupermarket.defs import *
from toysupermarket.utils import *
import time
import threading
from toysupermarket.pn532_common import connect_pn532, prepare_reader, poll_once
from toysupermarket.nfc_log import nfc_log
from toysupermarket.printer import Printer


products = Products()
printer = Printer()
food_emojis = products.get_images()


# ---------- Icon Grid Window (Popup) ----------
def build_icon_grid_popup():

    food_emojis = products.get_images()
    emoji_list = list(food_emojis.keys())
    n = len(emoji_list)
    grid_size = int(n ** 0.5) if int(n ** 0.5) ** 2 == n else int(n ** 0.5) + 1
    icons = [emoji_list[i*grid_size:(i+1)*grid_size] for i in range(grid_size)]
    emoji_font = ("Noto Color Emoji", 56, "bold")
    layout = [[sg.Button(item, size=(int(16/grid_size), 2), font=emoji_font) for item in row] for row in icons]
    layout.append([sg.Button("Close", key="CLOSE", size=(12, 3), font=("Noto Color Emoji", 56, "bold"))])

    window = sg.Window(
        "Select Product",
        layout,
        modal=True,
        finalize=True,
        resizable=False,
        size=WINDOW_SIZE,
        element_justification='center',
    )

    return window, food_emojis

def manual_product_popup(window,food_emojis):
    while True:
        event, _ = window.read()
        if event in (sg.WINDOW_CLOSED, "CLOSE"):
            window.close()
            return False

        else:
            barcode = food_emojis[event]
            product = products.get_product_by_barcode(barcode)
            break

    window.close()
    if product:
        return product

def build_main_window():
    # Build icon grid layout for tab
    emoji_list = list(food_emojis.keys())
    n = len(emoji_list)
    grid_size = int(n ** 0.5) if int(n ** 0.5) ** 2 == n else int(n ** 0.5) + 1
    icons = [emoji_list[i*grid_size:(i+1)*grid_size] for i in range(grid_size)]
    icon_tab_layout = [[sg.Button(item, size=(int(12/grid_size), 1), font=EMOJI_FONT) for item in row] for row in icons]
    icon_tab_layout.append([sg.Button("❌", key="CLOSE_EMOJI_POPUP", size=(4, 1), font=EMOJI_FONT)])

    product_table = sg.Table(
        values=[],
        headings=TABLE_HEADINGS,
        key=TABLE_KEY,
        auto_size_columns=False,
        col_widths=TABLE_COL_WIDTHS,
        justification='center',
        font=TABLE_FONT,
        num_rows=TABLE_NUM_ROWS,
        row_height=TABLE_ROW_HEIGHT,
        enable_events=False,
        expand_x=False,
        expand_y=False,
        background_color=TABLE_BG_COLOR
    )

    product_column = [
        [product_table]
    ]

    right_column = [
        [sg.Push(),
        sg.Frame('', [[sg.Text("Subtotal: ₪0.00", key=SUBTOTAL_KEY, justification='center', font=SUBTOTAL_FONT, size=SUBTOTAL_SIZE, background_color=SUBTOTAL_BG_COLOR)]],
            background_color=SUBTOTAL_BG_COLOR, pad=(0, 10), border_width=2, element_justification='center'),
        sg.Push()],
        [sg.Button("💵", size=BUTTON_SIZE, key=CHECKOUT_KEY, font=BUTTON_FONT)],
        [sg.Button("➕", size=BUTTON_SIZE, key=ADD_MANUAL_KEY, font=BUTTON_FONT)],
        [sg.Button("❌", size=BUTTON_SIZE, key=MAIN_EXIT_KEY, font=BUTTON_FONT)],
        [sg.Button("🗑️", size=BUTTON_SIZE, key=REMOVE_ITEM_KEY, font=BUTTON_FONT)],
    ]

    main_tab_layout = [
        [sg.Input(key="BARCODE", size=(20, 1), font=("Helvetica", 24))],
        [sg.Column(product_column, expand_x=True, expand_y=True),
        sg.VSeparator(),
        sg.Column(right_column, vertical_alignment='center', element_justification='center', expand_y=True)]
    ]


    tab_group = sg.TabGroup([
        [sg.Tab("Main", main_tab_layout, key="TAB_MAIN"),
         sg.Tab("Products", icon_tab_layout, key="TAB_PRODUCTS")]
    ], key="TABGROUP", expand_x=True, expand_y=True)
    layout = [[tab_group]]

    window = sg.Window(
        WINDOW_TITLE,
        layout,
        finalize=True,
        resizable=True,
        size=WINDOW_SIZE,
        return_keyboard_events=True
    )
    window.Maximize()
    return window

def run_gui():

    window = build_main_window()
    table_data = []
    subtotal = 0.00
    window["BARCODE"].bind("<Return>", "_Enter")  # Already in your code
    threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/welcome.wav",), daemon=True).start()
    selected_products = []


    while True:
        event, values = window.read()
        if event == sg.WIN_CLOSED or event == 'Control-x' or event == MAIN_EXIT_KEY:
            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/goodbye.wav",), daemon=True).start()  # Play exit sound

            break
        elif event == REMOVE_ITEM_KEY:

            selected_rows = values[TABLE_KEY]

            if selected_rows:
                row_index = selected_rows[0]
                table_data.pop(row_index)
                window[TABLE_KEY].update(values=table_data)
                removed_product = selected_products.pop(row_index)
                subtotal -= float(removed_product['price'])
                window[SUBTOTAL_KEY].update(f"Subtotal: ₪{subtotal:.2f}")
                threading.Thread(target=play_sound, args=(VOICE_DIR+'/byebye.wav',), daemon=True).start()  # Play product removed sound

            else:
                threading.Thread(target=play_sound, args=(VOICE_DIR+'/error.wav',), daemon=True).start()  # Play product removed sound

                sg.popup(
                    "⚠️ No item selected to remove!",
                    title="Error",
                    custom_text=("❌"),
                    font=("Helvetica", 32),
                    image=None,
                    icon=None,
                    keep_on_top=True,
                    modal=True,
                    auto_close=True,
                    auto_close_duration=5,
                    line_width=60,
                )


        elif event == ADD_MANUAL_KEY:
            try:
                window["TABGROUP"].Widget.select(1)
                event, values = window.read()
                barcode = food_emojis[event]
                product = products.get_product_by_barcode(barcode)

                if product:
                    table_data.append([product['emoji'], f"₪{product['price']}"])
                    selected_products.append(product)
                    window[TABLE_KEY].update(values=table_data)
                    window[TABLE_KEY].Widget.yview_moveto(1.0)  #
                    window.refresh()
                    subtotal += float(product['price'])
                    window[SUBTOTAL_KEY].update(f"Subtotal: ₪{subtotal:.2f}")
                    threading.Thread(target=play_sound, args=(product['sound_path'],), daemon=True).start()  # Play sound
            except Exception as e:
                print("Error adding product:", e)
            window["BARCODE"].update("")  # clear input
            window["BARCODE"].set_focus()
            window["TABGROUP"].Widget.select(0)

        elif event == "BARCODE_Enter":
            window["BARCODE"].set_focus()
            barcode = values["BARCODE"]
            product = products.get_product_by_barcode(barcode)

            if product:
                selected_products.append(product)

                table_data.append([product['emoji'], f"₪{product['price']}"])
                window[TABLE_KEY].update(values=table_data)
                window[TABLE_KEY].Widget.yview_moveto(1.0)  #
                window.refresh()
                subtotal += float(product['price'])
                window[SUBTOTAL_KEY].update(f"Subtotal: ₪{subtotal:.2f}")
                window[TABLE_KEY].update(select_rows=[len(table_data)-1])
                threading.Thread(target=play_sound, args=(product['sound_path'],), daemon=True).start()  # Play product added sound

            window["BARCODE"].update("")  # clear input
            window["BARCODE"].set_focus()


            if event == "CLOSE_EMOJI_POPUP":
                window["TABGROUP"].Widget.select(0)

        elif event == CHECKOUT_KEY:
            if  len(selected_products)==0:
                threading.Thread(target=play_sound, args=(VOICE_DIR+'/error.wav',), daemon=True).start()  # Play product removed sound
                sg.popup(
                    "⚠️ No products to checkout!",
                    title="Error",
                    custom_text=("❌"),
                    font=("Helvetica", 32),
                    image=None,
                    icon=None,
                    keep_on_top=True,
                    modal=True,
                    auto_close=True,
                    auto_close_duration=5,
                    line_width=60,
                )


                continue  # No products to checkout

            numpad_layout = [
                [sg.Button(str(i), size=(4, 2), key=str(i), font=("Helvetica", 34)) for i in range(j, j+3)]
                for j in range(1, 10, 3)
            ]
            num_input = sg.Input(key="NUMS_CODE", size=(20, 1), font=("Helvetica", 28

                                                                      ), enable_events=True)
            numpad_layout.append([num_input])
            numpad_layout.append([
                sg.Button("💲", size=(12, 2), key="PAY", font=("Noto Color Emoji", 20))
            ])
            numpad_layout.append([
                sg.Button("❌", size=(12, 2), key=POPUP_EXIT_KEY, font=("Noto Color Emoji", 20))
            ])

            popup = sg.Window(
                "Select Payment Method",
                numpad_layout,
                finalize=True,
                return_keyboard_events=True,
                element_justification='center',
                keep_on_top=True,
                size=WINDOW_SIZE,
            )
            popup.Maximize()
            popup.TKroot.attributes('-topmost', True)
            popup["NUMS_CODE"].set_focus()  # <-- Add this line
            selected_method = None
            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/enter_code.wav",), daemon=True).start()  # Play selection sound
            while True:

                event, _ = popup.read()
                if event in [sg.WINDOW_CLOSED] or event ==POPUP_EXIT_KEY:
                    break
                # Button click (1-9)
                if event in [str(i) for i in range(1, 10)]:
                    selected_method = event
                    # Simulate button press visual
                    popup[event].update(button_color=("white", "#0078D7"))
                    threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/keypressed.wav",), daemon=True).start()  # Play button press sound

                    current = num_input.get()
                    num_input.update(value=current + event)
                    popup.refresh()
                    time.sleep(0.1)
                    popup[event].update(button_color=sg.theme_button_color())
                # Keyboard input (1-9) and keypad events using KEYPAD_MAP
                if isinstance(event, str):
                    # Use KEYPAD_MAP from defs.py
                    if event in KEYPAD_MAP:
                        mapped = KEYPAD_MAP[event]
                        if mapped.isdigit() and 1 <= int(mapped) <= 9:
                            selected_method = mapped
                            # Simulate button press visual
                            popup[mapped].update(button_color=("white", "#0078D7"))
                            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/keypressed.wav",), daemon=True).start()  # Play button press sound

                            current = num_input.get()
                            num_input.update(value=current + mapped)
                            popup.refresh()
                            time.sleep(0.1)
                            popup[mapped].update(button_color=sg.theme_button_color())

                    # If event is a digit
                    elif len(event) == 1 and event.isdigit() and 1 <= int(event) <= 9:
                        selected_method = event

                        popup[event].update(button_color=("white", "#0078D7"))
                        popup.refresh()
                        time.sleep(0.1)
                        popup[event].update(button_color=sg.theme_button_color())
                    # If event is a keypress like '1:65' (PySimpleGUI format)
                    elif ':' in event:
                        key_val = event.split(':')[0]

                        if key_val.isdigit() and 1 <= int(key_val) <= 9:
                            selected_method = key_val
                            popup[key_val].update(button_color=("white", "#0078D7"))
                            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/keypressed.wav",), daemon=True).start()  # Play button press sound
                            popup.refresh()
                            time.sleep(0.1)
                            popup[key_val].update(button_color=sg.theme_button_color())

                # Button click Pay
                if event == "PAY" or event =='KP_Enter:104'or event =='Return:36':
                    # Show payment instruction window (smaller, with animation and close button)
                    animation = sg.Text(".", key="ANIM", font=("Helvetica", 32), justification="center", expand_x=True)
                    pay_layout = [
                        [sg.Text("💳", font=("Helvetica", 60), justification="center", expand_x=True)],
                        [sg.Text("Please hold your credit card or chip near the reader", font=("Helvetica", 28), justification="center", expand_x=True)],
                        [animation],
                        [sg.Button("❌", key="PAY_CLOSE", font=("Noto Color Emoji", 20), size=(14, 4))]
                    ]
                    pay_win = sg.Window(
                        "Payment",
                        pay_layout,
                        modal=True,
                        finalize=True,
                        size=WINDOW_SIZE,
                        element_justification='center',
                    )
                    # popup.TKroot.attributes('-topmost', False)
                    pay_win.TKroot.attributes('-topmost', True)  # Force on top
                    anim_frames = [".", "..", "...", "   "]
                    anim_idx = 0
                    pn532 = None
                    nfc_listens = 0
                    scan_deadline = None
                    nfc_error = None
                    try:
                        pn532, _, _, _ = connect_pn532(source="checkout")
                        prepare_reader(pn532, source="checkout")
                        scan_deadline = time.monotonic() + 120
                        nfc_log("checkout", "payment window open")
                    except Exception as exc:
                        nfc_error = str(exc)
                        nfc_log("checkout", f"init failed {exc}")

                    card_detected = False
                    nfc_heartbeat = time.monotonic()
                    while True:
                        event, _ = pay_win.read(timeout=400)
                        if event in (sg.WINDOW_CLOSED, "PAY_CLOSE"):
                            nfc_log("checkout", "payment cancelled by user")
                            break
                        pay_win["ANIM"].update(anim_frames[anim_idx])
                        anim_idx = (anim_idx + 1) % len(anim_frames)

                        if nfc_error:
                            pay_win.close()
                            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/error.wav",), daemon=True).start()
                            sg.popup(
                                "NFC reader error.\nSee nfc.log on the Pi.",
                                title="NFC Error",
                                custom_text=("❌"),
                                font=("Helvetica", 24),
                                keep_on_top=True,
                                modal=True,
                                auto_close=True,
                                auto_close_duration=8,
                            )
                            break

                        if pn532 is not None and scan_deadline is not None:
                            try:
                                uid, nfc_listens = poll_once(pn532, nfc_listens)
                            except Exception as exc:
                                nfc_error = str(exc)
                                nfc_log("checkout", f"scan failed {exc}")
                                continue
                            if time.monotonic() - nfc_heartbeat >= 5:
                                nfc_log("checkout", f"waiting for card listen_ok={nfc_listens}")
                                nfc_heartbeat = time.monotonic()
                            if uid:
                                nfc_log("checkout", f"paid uid={[hex(x) for x in uid]} listen_ok={nfc_listens}")
                                card_detected = True
                            elif time.monotonic() >= scan_deadline:
                                nfc_log("checkout", f"timeout listen_ok={nfc_listens}")
                                card_detected = False

                        if pn532 is not None and (card_detected or time.monotonic() >= scan_deadline):
                            if card_detected:
                                pay_win["ANIM"].update("")
                                threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/success.wav",), daemon=True).start()
                                anim_sizes = [120, 140, 160, 140, 120, 140, 160, 140]
                                success_win = sg.Window(
                                    "Payment Success",
                                    [[sg.Text("✌", key="EMOJI", font=("Helvetica", 80), justification="center")]],
                                    modal=True,
                                    finalize=True,
                                    size=(300, 250),
                                    element_justification='center',
                                )
                                success_win.TKroot.attributes('-topmost', True)
                                for i in range(8):
                                    size = anim_sizes[i % len(anim_sizes)]
                                    success_win["EMOJI"].update("✌", font=("Helvetica", size))
                                    success_win.refresh()
                                    time.sleep(0.2)
                                success_win.close()
                                printer.print_data(selected_products)
                                table_data.clear()
                                window[TABLE_KEY].update(values=table_data)
                                subtotal = 0.00
                                selected_products = []
                                window[SUBTOTAL_KEY].update(f"Subtotal: ₪{subtotal:.2f}")
                                break
                            pay_win.close()
                            threading.Thread(target=play_sound, args=(f"{VOICE_DIR}/error.wav",), daemon=True).start()
                            sg.popup(
                                "No card detected. Try again and hold the card closer to the reader.",
                                title="NFC Timeout",
                                custom_text=("❌"),
                                font=("Helvetica", 24),
                                keep_on_top=True,
                                modal=True,
                                auto_close=True,
                                auto_close_duration=5,
                            )
                            break

                        if event in (sg.WINDOW_CLOSED, "PAY_CLOSE"):
                            nfc_log("checkout", "payment cancelled by user")
                            break
                    pay_win.close()
                    break

            popup.close()
            window["BARCODE"].set_focus()
