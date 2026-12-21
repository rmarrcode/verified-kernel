import os
import sys

# Lets the tests do `from _impl import cnn, vit` however pytest was started.
sys.path.insert(0, os.path.dirname(__file__))

