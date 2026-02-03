# Copyright (c) 2020 xlwrap

# Python stdlib imports
from __future__ import annotations
import string
#
# Python stdlib imports
import re

# package imports
from pyweight.utils.xlwrap.wbsystem.pylightxl import (utility_index2address,
                                                      utility_address2index,
                                                      utility_columnletter2num)


def get_cell_name(cell_name:int|str|tuple,
                  row:int=1) -> str:
    """ """
    1 / 0
    if isinstance(cell_name, int): # Rows
        cell_name = f"A{cell_name}"
    
    elif isinstance(cell_name, str): # Cols
        if re.search(r"\:", cell_name):
            1/0        
        numbers = re.findall('[0-9]+', cell_name)
        if not numbers:
            cell_name = f"{cell_name}{row}"
            
    elif isinstance(cell_name, tuple):
        cell_name = utility_index2address(row=cell_name[1], col=cell_name[0])
        
    else:
        raise IOError(f"Cell name : {cell_name} not valid")
    
    return cell_name
#
#
def get_col_name(cell_name: int | str | tuple) -> str:
    """ """
    #1 / 0
    if isinstance(cell_name, int): 
        if cell_name >  16_384:
            raise IOError(f'number of cols exced maximum')        
        cell = ColumnName()
        cell_name = cell.get_column_name(cell_name)
        cell_name = f"{cell_name}1"
    
    elif isinstance(cell_name, str): # Cols
        if re.search(r"\:", cell_name):
            #cells = cell_name.split(':')
            #cell_name = []
            #for cell in cells:
            #    numbers = re.findall('[0-9]+', cell)
            #    if not numbers:
            #        cell = f"{cell}1"
            #    cell_name.append(cell)
            #return cell_name
            cell_name = get_cell_gap(cell_name)
        else:
            cell_number = re.findall('[0-9]+', cell_name)
            if cell_number:
                cell_number = cell_number[0]
                cell_name = cell_name.replace(cell_number, '')
                #cell_name = f"{cell_name}{numbers}"
            else:
                cell_number = 1
            #
            col_test = col2num(cell_name)
            if col_test >  16_384:
                raise IOError(f'number of cols exced maximum')
            cell_name = f"{cell_name}{cell_number}"
            
    elif isinstance(cell_name, tuple):
        row = cell_name[1]
        col = cell_name[0]
        if isinstance(col, str):
            col = col2num(col)
        if col >  16_384:
            raise IOError(f'number of cols exced maximum')        
        cell_name = utility_index2address(row=row,
                                          col=col)
        
    else:
        raise IOError(f"Cell name : {cell_name} not valid")
    
    return cell_name
#
#
def col2num(col_str: str):
    """ Convert base26 column string to number. """
    expn = 0
    col_num = 0
    for char in reversed(col_str):
        col_num += (ord(char) - ord('A') + 1) * 26**expn
        expn += 1
    return col_num
#
#
def get_row_column(data_list: list, header: str):
    """ """
    row = [x for x, item in enumerate(data_list) if header in item]
    col = [x for x, item in enumerate(data_list[row[0]]) if item == header]
    return [row[0], col[0]]
#
#
def get_cell_gap(cell_name: str):
    """ """
    # if re.search(r"\:", cell_name):
    tokens = re.split(r'[:]', cell_name)

    row_i, col_i = utility_address2index(tokens[0])
    row_j, col_j = utility_address2index(tokens[1])

    cells = []
    for i in range(row_i, row_j + 1):
        for j in range(col_i, col_j + 1):
            cells.append(utility_index2address(row=i, col=j))
    return cells
#
#
def letter2num(letters, zbase=False):
    """A = 1, C = 3 and so on. Convert xlwrap style column enumeration to a number.
    
    Answers:
    A = 1, Z = 26, AA = 27, AZ = 52, ZZ = 702, AMJ = 1024

    >>> letter2num('A') == 1
    True
    >>> letter2num('Z') == 26
    True
    >>> letter2num('AZ') == 52
    True
    >>> letter2num('ZZ') == 702
    True
    >>> letter2num('AMJ') == 1024
    True
    >>> letter2num('AMJ', zbase=True) == 1023
    True
    >>> letter2num('A', zbase=True) == 0
    True
    """
    letters = letters.upper()
    res = 0
    weight = len(letters) - 1
    for i, c in enumerate(letters):
        res += (ord(c) - 64) * 26**(weight - i)
    if not zbase:
        return res
    return res - 1
#
#
class ColumnName(dict):
    """
    """
    def __init__(self):
        super(ColumnName, self).__init__()
        self.alphabet = string.ascii_uppercase
        self.alphabet_size = len(self.alphabet)

    def __missing__(self, column_number):
        ret = self[column_number] = self.get_column_name(column_number)
        return ret

    def get_column_name(self, column_number: int):
        if column_number <= self.alphabet_size:
            return self.alphabet[column_number - 1]
        else:
            return self.alphabet[int(((column_number - 1) / self.alphabet_size)) - 1] + self.alphabet[((column_number - 1) % self.alphabet_size)]
#
#
class CellName(dict):
    """
    """

    def __init__(self):
        import string
        super(CellName, self).__init__()
        self.alphabet = string.ascii_uppercase
        self.alphabet_size = len(self.alphabet)

    def __missing__(self, column_number:int):
        ret = self[column_number] = self.get_col_name(column_number)
        return ret

    def get_col_name(self, column_number):
        """ """
        if column_number <= self.alphabet_size:
            return self.alphabet[column_number - 1]
        else:
            return self.alphabet[int(((column_number - 1) / self.alphabet_size)) - 1] + self.alphabet[
                ((column_number - 1) % self.alphabet_size)]
    
    def get_col_number(self, col_name:str):
        """ """
        numbers = re.findall('[0-9]+', col_name)
        if numbers:
            row, cname = utility_address2index(col_name)
            #row, cname
        else:
            cname = utility_columnletter2num(col_name)
            row = 1
        return cname, row
    
    def cell_name(self, column: int, row: int):
        """ return cell name"""
        col = self.get_col_name(column)
        name = f"{col}{row}".upper()
        return name
#
#
class CellFormulaBasic:
    __slots__ = ['units', '_wb', '_wb_name',
                 '_wb_write', '_cells', 'cell_tools']
    tools: dict = {}

    def __init__(self):
        """
        """
        self._cells: dict = {}
        self.cell_tools = CellName()

    #
    def __setitem__(self, key, formula):
        """ """
        if isinstance(formula, str) and formula[0] == '=':
            value = formula[1:]
        else:
            value = (formula,)
            formula = '=' + formula
        #
        cell_name = get_cell_name(key)
        self._cells[cell_name] = value
        #
        self.to_cell(cell_name, formula)

    def __getitem__(self, key):
        """ """
        cell_name = get_cell_name(key)
        cell = self._cells[cell_name]
        if isinstance(cell, str):
            return eval(cell, CellFormulaBasic.tools, self)
        return cell[0]
    #
    # ---------------------------------
    #
    def get_formula(self, key):
        """ """
        cell_name = get_cell_name(key)
        cell = self._cells[cell_name]
        if isinstance(cell, str):
            return '=' + cell
        return cell[0]
    #
#
#
class SpreadSheetTool:
    #__slots__ = ['_cells', 'tools']
    _cells = {}
    tools = {}
    def __init__(self):
        #self._cells = {}
        #self.tools = {}
        pass
        
    def __setitem__(self, key: str|int, formula):
        """ """
        if isinstance(formula, str) and formula[0] == '=':
            formula = formula[1:]
        else:
            formula = (formula,)
        self._cells[key] = formula

    def __getitem__(self, key: str|int):
        """ """
        c = self._cells[key]
        if isinstance(c, str):
            return eval(c, SpreadSheetTool.tools, self)
        return c[0]
    
    def getformula(self, key):
        """ """
        c = self._cells[key]
        if isinstance(c, str):
            return '=' + c
        return c[0]