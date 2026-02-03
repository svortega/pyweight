# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations

# package imports
from pyweight.database.main import ALM_database
#


class AssetLifeCycle:
    _slots__ = ['_db']

    def __init__(self):
        """
        """
        self._db = ALM_database()

    #
    @property
    def database(self):
        """ """
        return self._db

