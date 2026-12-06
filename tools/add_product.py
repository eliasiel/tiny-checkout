import csv
import FreeSimpleGUI as sg
import requests
import os
from toysupermarket.config import CATALOG_PATH

CSV_FILE = CATALOG_PATH

# Define the CSV columns
CSV_FIELDS = ['product_name', 'barcode', 'emoji', 'sound_path', 'price']

EMOJI_API = 'https://emoji-api.com/emojis'

def append_product_to_csv(product):
    has_rows = CSV_FILE.exists() and CSV_FILE.stat().st_size > 0
    fields = CSV_FIELDS
    if has_rows:
        with CSV_FILE.open(newline='', encoding='utf-8') as existing:
            fields = next(csv.reader(existing))
        if set(fields) != set(CSV_FIELDS):
            raise ValueError('Catalog header does not match the product fields')
    with CSV_FILE.open('a', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        if not has_rows:
            writer.writeheader()
        writer.writerow(product)

def get_emoji_for_name(name):
    api_key = os.environ.get('EMOJI_API_KEY', '').strip()
    if not api_key:
        return ''
    try:
        resp = requests.get(EMOJI_API, params={'search': name, 'access_key': api_key}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data:
                return data[0]['character']
    except Exception:
        print('Emoji lookup unavailable; enter an emoji manually.')
    return ''

def scan_barcode():
    layout = [
        [sg.Text('Scan barcode:', font=('Helvetica', 16))],
        [sg.Input(key='BARCODE', font=('Helvetica', 16), enable_events=True)],
        [sg.Text('Product name:'), sg.Input(key='NAME')],
        [sg.Text('Price:'), sg.Input(key='PRICE')],
        [sg.Text('Emoji:'), sg.Input(key='EMOJI')],
        [sg.Text('Sound path:'), sg.Input(key='SOUND')],
        [sg.Button('Add Product'), sg.Button('Exit')]
    ]
    window = sg.Window('Add Product to CSV', layout, finalize=True)
    window['BARCODE'].bind('<Return>', '_Enter')
    while True:
        event, values = window.read()
        if event in (sg.WINDOW_CLOSED, 'Exit'):
            break
        if event == 'BARCODE_Enter':
            window['NAME'].set_focus()
        if event == 'Add Product':
            barcode = values['BARCODE'].strip()
            name = values['NAME'].strip()
            price = values['PRICE'].strip()
            emoji = values['EMOJI'].strip()
            sound = values['SOUND'].strip()
            if not barcode or not name or not price:
                sg.popup('Barcode, name, and price are required!', keep_on_top=True)
                continue
            try:
                float(price)
            except ValueError:
                sg.popup('Price must be a number!', keep_on_top=True)
                continue
            emoji = values['EMOJI'].strip() or get_emoji_for_name(name)
            emoji_input = sg.popup_get_text('Suggested emoji: {}\nEmoji (press Enter to accept suggestion):'.format(emoji), keep_on_top=True)
            if emoji_input is not None:
                emoji = emoji_input
            product = {
                'barcode': barcode,
                'product_name': name,
                'price': price,
                'emoji': emoji,
                'sound_path': sound
            }
            append_product_to_csv(product)
            sg.popup('Product added!', keep_on_top=True)
            window['BARCODE'].update('')
            window['NAME'].update('')
            window['PRICE'].update('')
            window['EMOJI'].update('')
            window['SOUND'].update('')
            window['BARCODE'].set_focus()
    window.close()

if __name__ == '__main__':
    scan_barcode()
