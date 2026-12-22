import unittest
from streamlit.testing.v1 import AppTest


class DemoTests(unittest.TestCase):
    def test_changing_validation_task_updates_scores(self):
        app = AppTest.from_file("src/demo.py", default_timeout=90).run()
        self.assertFalse(app.exception)
        first = app.metric[0].value
        app.radio[0].set_value("Specimen").run()
        self.assertFalse(app.exception)
        self.assertNotEqual(first, app.metric[0].value)
        app.selectbox[0].set_value("Training mean").run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.metric), 3)
