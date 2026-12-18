import unittest
from world import coords,parse,inside,demo,city,character
from PySide6.QtGui import QGuiApplication
app=QGuiApplication.instance() or QGuiApplication([])
class SceneTest(unittest.TestCase):
    def test_links(self):
        for s in ['55, 37','https://maps.example/@55,37,2a','https://example.com/#map=14/55/37']:
            self.assertEqual(coords(s),(55,37))
        for s in ['88,12','23,201','https://example.com/']:
            with self.assertRaises(ValueError):coords(s)
    def test_footprint(self):
        points=[dict(lat=a,lon=b) for a,b in [(0,0),(0,.0001),(.0001,.0001),(.0001,0),(0,0)]]
        blocks,roads=parse(dict(elements=[dict(tags={'building':'yes','building:levels':'3'},geometry=points),dict(tags={'highway':'path'},geometry=points[:2])]),0,0)
        self.assertAlmostEqual(blocks[0][1],9.3)
        self.assertTrue(inside(5,-5,blocks[0][0]))
        self.assertFalse(inside(15,0,blocks[0][0]))
        self.assertEqual(roads[0][1],2)
        self.assertGreater(len(city(blocks,roads).vertexData()),0)
    def test_demo(self):
        blocks,roads=demo()
        self.assertFalse(any(inside(0,0,p) for p,h in blocks))
        for mesh in [city(blocks,roads),*character()]:
            self.assertGreater(len(mesh.vertexData()),1000)
            self.assertEqual(len(mesh.vertexData())%120,0)
