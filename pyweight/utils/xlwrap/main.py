# Copyright (c) 2020 xlwrap

#
# Python stdlib imports
from __future__ import annotations
#import string

# package imports
#from .operations import CellName
from pyweight.utils.xlwrap.wbsystem.main import (WorkbookSystem,
                                                 NewWorkbookSystem)
from pyweight.utils.xlwrap.wbpkgs.main import WorkbookPkgs

#
#
#
class Spreadsheet:
    __slots__ = ['units', '_wb', '_wb_name',
                 '_cells', 'cell_tools']
    
    def __init__(self):
        """
        """
        self._cells:dict = {}
    #
    #
    # ---------------------------------
    #
    def excel(self, wb_name:str|None = None):
        """
        """
        if wb_name:
            try:
                #self._wb = WorkbookSystem(wb_name)
                self._wb = WorkbookPkgs(wb_name)
            except ModuleNotFoundError:
                try:
                    self._wb = WorkbookSystem(wb_name)
                except PermissionError:
                    raise PermissionError(f'Close spreadheet: {wb_name}')
        else:
            self._wb = NewWorkbookSystem()
        return self._wb       
    #
    # ---------------------------------
    #
    #
#
#


