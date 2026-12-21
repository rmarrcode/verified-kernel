"""Picks which implementation the tests run against.

    pytest quiz                    -> your code in quiz/cnn.py and quiz/vit.py
    QUIZ_SOLUTIONS=1 pytest quiz   -> the reference answers in quiz/solutions/
"""
import importlib
import os

PREFIX = "solutions." if os.environ.get("QUIZ_SOLUTIONS") else ""

cnn = importlib.import_module(PREFIX + "cnn")
vit = importlib.import_module(PREFIX + "vit")

