"""Host-side checks; no GUI, GPIO, network, or printer is operated."""
import csv
import importlib.util
import os
import runpy
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import Mock, patch

from toysupermarket.config import PROJECT_ROOT, VOICE_DIR
from toysupermarket.products import Products
from toysupermarket.printer import Printer


class PackageEntryTests(unittest.TestCase):
    def test_module_entry_point_opens_checkout(self):
        gui = types.ModuleType('toysupermarket.gui')
        gui.run_gui = Mock()
        with patch.dict(sys.modules, {'toysupermarket.gui': gui}):
            runpy.run_module('toysupermarket', run_name='__main__')
        gui.run_gui.assert_called_once_with()


class CatalogTests(unittest.TestCase):
    def test_bundled_catalog_has_unique_codes_and_existing_audio(self):
        catalog = Products()
        codes = [p['barcode'] for p in catalog.products]
        self.assertEqual(len(codes), len(set(codes)))
        self.assertGreater(len(codes), 0)
        for product in catalog.products:
            self.assertTrue(Path(product['sound_path']).is_file())
            self.assertGreaterEqual(float(product['price']), 0)

    def test_default_catalog_is_independent_of_working_directory(self):
        original = Path.cwd()
        with tempfile.TemporaryDirectory() as directory:
            try:
                os.chdir(directory)
                self.assertTrue(Products().products)
            finally:
                os.chdir(original)

    def test_lookup_and_unknown_code(self):
        catalog = Products()
        first = catalog.products[0]
        self.assertEqual(catalog.get_product_by_barcode(first['barcode']), first)
        self.assertIsNone(catalog.get_product_by_barcode('not-a-product'))

    def test_empty_catalog(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'empty.csv'
            p.write_text('barcode,product_name,price,emoji,sound_path\n')
            self.assertEqual(Products(p).get_products(), {})

    def test_relative_voice_paths_resolve(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'catalog.csv'
            p.write_text('barcode,product_name,price,emoji,sound_path\n1,Apple,2,A,assets/voices/apple.wav\n')
            self.assertEqual(Products(p).get_product('1')['sound_path'], str(VOICE_DIR / 'apple.wav'))


class ReceiptTests(unittest.TestCase):
    def test_receipt_total_currency_and_cut_commands(self):
        with patch.object(Printer, 'load_image_bytes', return_value=b'LOGO'):
            data = Printer().prepare_data([
                {'product_name': 'Apple', 'price': '₪2.50'},
                {'product_name': 'Milk', 'price': '3.00'},
            ])
        self.assertTrue(data.startswith(b'\x1b@'))
        self.assertIn(b'SUBTOTAL: 5.50', data)
        self.assertIn(b'LOGO', data)
        self.assertTrue(data.endswith(b'\x1dV\x00'))

    def test_invalid_receipt_price_does_not_crash(self):
        with patch.object(Printer, 'load_image_bytes', return_value=b''):
            data = Printer().prepare_data([{'product_name': 'Unknown', 'price': 'invalid'}])
        self.assertIn(b'SUBTOTAL: 0.00', data)

    def test_print_uses_selected_queue_without_real_printing(self):
        with patch('toysupermarket.printer.subprocess.run') as run, patch.object(Printer, 'load_image_bytes', return_value=b''):
            Printer('test-queue').print_data([])
        self.assertEqual(run.call_args_list[0].args[0], ['cancel', '-a', 'test-queue'])
        self.assertEqual(run.call_args_list[1].args[0], ['lp', '-d', 'test-queue', '-o', 'raw'])
        self.assertIsInstance(run.call_args_list[1].kwargs['input'], bytes)


def load_isolated(name, filename, modules):
    spec = importlib.util.spec_from_file_location(name, PROJECT_ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, modules):
        spec.loader.exec_module(module)
    return module


class NfcPollingTests(unittest.TestCase):
    def setUp(self):
        digital = types.ModuleType('digitalio')
        digital.DigitalInOut = Mock()
        digital.Direction = Mock()
        package = types.ModuleType('adafruit_pn532')
        package.spi = types.ModuleType('adafruit_pn532.spi')
        self.module = load_isolated('nfc_under_test', 'toysupermarket/pn532_common.py', {
            'board': types.ModuleType('board'), 'busio': types.ModuleType('busio'),
            'digitalio': digital, 'adafruit_pn532': package, 'adafruit_pn532.spi': package.spi,
        })
        self.reader = Mock(spec=['listen_for_passive_target', 'get_passive_target'])
        self.reader.listen_for_passive_target.return_value = True

    def test_pending_scan_is_not_replaced(self):
        self.reader.get_passive_target.return_value = None
        _, listens = self.module.poll_once(self.reader)
        _, listens = self.module.poll_once(self.reader, listens)
        self.assertEqual(listens, 1)
        self.reader.listen_for_passive_target.assert_called_once()

    def test_tag_completion_allows_next_scan(self):
        self.reader.get_passive_target.side_effect = [b'tag', None]
        uid, listens = self.module.poll_once(self.reader)
        self.assertEqual(uid, b'tag')
        _, listens = self.module.poll_once(self.reader, listens)
        self.assertEqual(listens, 2)

    def test_unacknowledged_scan_raises(self):
        self.reader.listen_for_passive_target.return_value = False
        with self.assertRaises(RuntimeError):
            self.module.poll_once(self.reader)
        self.reader.get_passive_target.assert_not_called()


class EmojiLookupTests(unittest.TestCase):
    def setUp(self):
        self.requests = Mock()
        self.module = load_isolated('product_entry_under_test', 'tools/add_product.py', {
            'FreeSimpleGUI': types.ModuleType('FreeSimpleGUI'), 'requests': self.requests,
        })

    def test_append_preserves_existing_catalog_column_order(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'products.csv'
            path.write_text('product_name,barcode,emoji,sound_path,price\n')
            self.module.CSV_FILE = path
            self.module.append_product_to_csv({'barcode': '42', 'product_name': 'Pear', 'price': '4', 'emoji': 'P', 'sound_path': ''})
            product = Products(path).get_product('42')
            self.assertEqual(product['product_name'], 'Pear')
            self.assertEqual(product['price'], '4')

    def test_new_catalog_gets_header(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'new.csv'
            self.module.CSV_FILE = path
            self.module.append_product_to_csv({'barcode': '42', 'product_name': 'Pear', 'price': '4', 'emoji': 'P', 'sound_path': ''})
            self.assertEqual(len(Products(path).products), 1)

    def test_unexpected_catalog_header_is_rejected_without_appending(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'products.csv'
            path.write_text('unexpected,columns\n')
            self.module.CSV_FILE = path
            with self.assertRaises(ValueError):
                self.module.append_product_to_csv({})
            self.assertEqual(path.read_text(), 'unexpected,columns\n')

    def test_no_key_means_no_network_request(self):
        with patch.dict(os.environ, {'EMOJI_API_KEY': ''}):
            self.assertEqual(self.module.get_emoji_for_name('Apple'), '')
        self.requests.get.assert_not_called()

    def test_configured_lookup_has_timeout_and_parameters(self):
        self.requests.get.return_value.status_code = 200
        self.requests.get.return_value.json.return_value = [{'character': 'A'}]
        with patch.dict(os.environ, {'EMOJI_API_KEY': 'test-placeholder'}):
            self.assertEqual(self.module.get_emoji_for_name('Green apple'), 'A')
        self.assertEqual(self.requests.get.call_args.kwargs['timeout'], 5)
        self.assertEqual(self.requests.get.call_args.kwargs['params']['search'], 'Green apple')

    def test_lookup_error_does_not_print_secret_bearing_exception(self):
        self.requests.get.side_effect = RuntimeError('private-request-details')
        with patch.dict(os.environ, {'EMOJI_API_KEY': 'test-placeholder'}), patch('builtins.print') as output:
            self.assertEqual(self.module.get_emoji_for_name('Apple'), '')
        self.assertNotIn('private-request-details', str(output.call_args))


if __name__ == '__main__':
    unittest.main()
