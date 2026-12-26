import unittest

from PySide6.QtCore import QPoint

from desktop_app.mascot.attachment import AttachmentEngine

class MockMascot:
    def width(self):
        return 320

    def height(self):
        return 360

class AttachmentContractTests(unittest.TestCase):
    def setUp(self):
        self.engine = AttachmentEngine(MockMascot())

    def test_required_methods(self):
        methods = [
            "offset",
            "valid_target",
            "set_anchor",
            "seat_position",
            "corner_position",
            "logical_point",
            "snap",
            "detach",
            "update"
        ]

        for method in methods:
            with self.subTest(method=method):
                self.assertTrue(
                    callable(getattr(self.engine, method, None))
                )

    def test_anchor_initially_unavailable(self):
        self.assertFalse(self.engine.anchor_ready)

    def test_valid_anchor(self):
        self.engine.set_anchor(.5, .75)

        self.assertTrue(self.engine.anchor_ready)

        self.assertEqual(
            self.engine.offset(),
            QPoint(160, 270)
        )

    def test_invalid_anchor(self):
        self.engine.set_anchor(float("nan"), .75)

        self.assertFalse(self.engine.anchor_ready)

    def test_out_of_range_anchor(self):
        self.engine.set_anchor(1.5, .75)

        self.assertFalse(self.engine.anchor_ready)

    def test_anchor_updates(self):
        self.engine.set_anchor(.5, .75)
        self.engine.set_anchor(.4, .6)

        self.assertEqual(
            self.engine.offset(),
            QPoint(128, 216)
        )

if __name__ == "__main__":
    unittest.main(verbosity=2)
