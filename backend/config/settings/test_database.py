import os

from .test import *
from config.database_safety import isolated_test_database

DATABASES = {"default": isolated_test_database(os.environ)}
FCP_DATABASE_ACCESS = "isolated-test"
