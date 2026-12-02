"""
Putting the NullHandler on the top-level package logger, so
user's application decides where their logs go/do.
"""

import logging

logging.getLogger(__name__).addHandler(logging.NullHandler())
