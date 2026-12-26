import unittest
from unittest.mock import patch
from core.converter import convert, MAPS
from core.languages import SAMPLES, LANGS, LABELS, default_layout
import main

class International(unittest.TestCase):
    def test_examples(self):
        expected=['سلام','سلام','مرحبا','привет','ışık','merhaba','γεια','שלום','привіт']
        self.assertEqual(set(SAMPLES),set(MAPS))
        for (layout,source),wanted in zip(SAMPLES.items(), expected,strict=True):
            with self.subTest(layout=layout):
                self.assertEqual(convert(source,layout),wanted)
                self.assertEqual(convert(wanted,layout,'back'),source)
    def test_turkish_shift(self):
        for name in ('Turkish Q','Turkish F'):
            chars='ıİiIşŞğĞüÜçÇöÖ'
            self.assertEqual(convert(convert(chars,name,'back'),name,'forward'),chars)
        self.assertEqual(convert('merhaba','Turkish F','back'),'kduof,f')
        self.assertEqual(convert('ışık test','Turkish Q'),'i;ik test')
    def test_languages(self):
        self.assertEqual(default_layout('tr'),'Turkish Q')
        self.assertEqual(default_layout('ru'),'Russian')
        self.assertEqual(default_layout('ar'),'Arabic 101')
        for messages in LABELS.values():
            self.assertEqual(set(messages),{'ar','tr','ru'})
    def test_migration(self):
        with patch('pathlib.Path.read_text',return_value='{"en":true,"count":23,"layout":"Russian"}'):
            opts=main.config()
        self.assertEqual((opts['lang'],opts['count'],opts['layout']),('en',23,'Russian'))
