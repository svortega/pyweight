# Copyright (c) 2020 xlwrap

# Python stdlib imports
from __future__ import annotations
from collections.abc import Mapping
#import string
import re
import os

# package imports
from pyweight.utils.xlwrap.wbsystem.pylightxl import(utility_address2index,
                                                     utility_index2address,
                                                     utility_columnletter2num)
from pyweight.utils.dfwrap.main import DBframework
from pyweight.utils.xlwrap.utils.operations import (SpreadSheetTool,
                                                    get_cell_gap)

import numpy as np


class WorkbookItem:
    __slots__ = ['_wb_name', '_wb_path', '_flag', 
                 'units', '_wb', '_ws', ]

    def __init__(self, wb_name: str):
        """
        """
        path = os.path.abspath(wb_name)
        self._wb_name = wb_name
        self._wb_path = path
        self._flag = True
    #
    @property
    def sheet(self):
        """ """
        return self._ws
    #
    @property
    def sheet_names(self):
        """ """
        return self._wb.ws_names
#
#
class SheetItem(Mapping):
    __slots__ = ['units', '_wb', '_cells']
                # '_labels', '_items']

    def __init__(self, wb: str):
        """
        """
        self._wb = wb
        #self._labels = []
        #self._items = []
    #
    # ---------------------------------
    #
    #
    #def __setitem__(self, name: int|str,
    #                values: tuple|list|dict|int|str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise(f"Sheet {name} already exist")
    #    except ValueError:
    #        self._labels.append(name)
    #        self._items.append(values)
    #
    #def __getitem__(self, name: int|str) -> tuple:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        return self._items[idx]
    #    except ValueError:
    #        raise IndexError(f' Sheet: {name} not valid')     
    #
    # ---------------------------------
    #
    def __len__(self) -> int:
        return len(self.ws_names)

    def __iter__(self):
        """
        """
        return iter(self.ws_names)

    def __contains__(self, value) -> bool:
        return value in self.ws_names     
#
#
class SheetItemOps:
    __slots__ = ['_wb', '_ws_name', '_df']

    def __init__(self, wb, ws_name: str):
        """ ws : sheet"""
        self._wb = wb
        self._ws_name = ws_name
    #
    #
    #@property
    def table(self, data: list|tuple|dict,
              column: list|None = None,
              cell: str|int = 'A1'):
        """
        """
        row_i, col_j = utility_address2index(cell)
        if isinstance(data, dict):
            column = list(data.keys())
            row = row_i + 1
            self.row[cell] = column
            for x, item in enumerate(data.values()):
                col = col_j + x
                address = utility_index2address(row, col)
                #print(address, item)
                self.column[address] = item
        else:
            1 / 0
        #1 / 0
    #
    #def to_df(self, row:int=1, column:int|str=1,
    #          skiprows:int|list=0, names:str|list|None=None):
    #    """ convert sheet data to dfwrap"""
    #    return self._df.get_df(row, column, skiprows, names)
    #
    #
    def groupby(self, column: list, values: list,
                funtion: str|None):
        """ """
        1 / 0
    #
    #
    def filter(self, column: str):
        """ """
        1 / 0
    #
    #
    def df(self, columns:str|list|None=None,
           skiprows:int|list=0,
           library: str|None=None):
        """ convert sheet data to dfwrap
        
        columns: select columns
        skiprows: 
        library: pandas,polars,arrow,numpy,dict
        """
        df = self._df.get_df(skiprows=skiprows,
                             columns=columns)
        #
        if not library:
            return df.to_native()
        else:
            match library:
                case 'pandas':
                    if df.implementation.is_pandas():
                        return df.to_native()
                    return df.to_pandas()
                case 'polars':
                    if  df.implementation.is_polars():
                        return df.to_native()
                    return df.to_polars()
                case 'arrow':
                    if  df.implementation.is_pyarrow():
                        return df.to_native()
                    return df.to_arrow()
                case 'duckdb':
                    if df.implementation.is_duckdb():
                        return df.to_native()
                    raise NotImplementedError
                case 'cudf':
                    if df.implementation.is_cudf():
                        return df.to_native()
                    raise NotImplementedError                
                case 'numpy':
                    return df.to_numpy()
                case 'dict':
                    return df.to_dict()
                case _:
                    raise IOError(f'library:{library} not valid')
            #1 / 0
    #
    @property
    def formula(self):
        """ Cell's formula writer """
        return self._formula    
#
#
class DataFrameBasic:
    __slots__ = ['_ws', '_wb', '_ws_name', '_wb_path', 
                 '_column', '_index', '_header', '_db']

    def __init__(self, index:int|bool=False, header:bool=False):
        """ ws : sheet"""
        self._index = index
        self._header = header        
        self._db = DBframework()
    #
    def get_df(self, columns: list|None,
               skiprows: int = 0):
        
        """ """
        if columns:
            data = self._column.get_data(skiprows=False)
            data = {item[skiprows]: item[skiprows+1:] for item in data}
            data = {key: data[key] for key in columns}
        else:
            data = self._column.get_data()
            data = list(map(list, zip(*data)))
            # find if column blank
            for idx, item in enumerate(data):
                if item[0]:
                    data = list(map(list, zip(*data[idx:])))
                    break
            #
            skiprows = 0
            data = {item[skiprows]: item[skiprows + 1:]
                    for item in data}
            columns = list(data.keys())
        #
        df = self._db.DataFrame(data)
        return df.select(columns)
#
#
class ColumnOpsBasic:
    __slots__ = ['_row', '_formula']

    def __init__(self):
        """ ws : sheet"""
        self._row:int = 1
        self._formula = SpreadSheetTool()
    #
    def pull_column(self, col_name: int|str):
        """ """
        cols = self.get_data(skiprows=False)
        
        if isinstance(col_name, int):
            cols =  [self._column_number(cols, col_number=col_name)]
        
        elif isinstance(col_name, str):
            if re.search(r"\:", col_name):
                try:
                    col_name = get_cell_gap(col_name)
                    temp = []
                    for item in col_name:
                        row, col = utility_address2index(item)
                        temp.append(cols[col - 1][row - 1:])
                    #1 / 0
                    cols = temp
                except:
                    tokens = re.split(r'[:]', col_name)
                    header = self._row_search(cols, col_name=tokens[0])
                    flag = False
                    temp = []
                    for item in header:
                        if item in [tokens[0]]:
                            flag = True
                        #
                        if flag and item:
                            temp.append(item)
                            if item in [tokens[1]]:
                                break

                    #
                    #header = temp
                    cols = [self._column_item(cols, col_name=item)
                            for item in temp]
                    #for item in header:
                    #    temp.extend(self._column_item(cols, col_name=item))
                    #cols = temp
            else:
                #
                cols = [self._column_item(cols, col_name=col_name)]
                #
                #numbers = re.findall('[0-9]+', col_name)
                #if numbers:
                #    row, col = utility_address2index(col_name)
                #    cols = [cols[col - 1][row - 1:]]
                #else:
                #    col_number = utility_columnletter2num(col_name)
                #    try:
                #        cols =  [self._column_number(cols, col_number=col_number)]
                #    except IOError:
                #        cols = [self._column_search(cols, col_name=col_name)]
        
        elif isinstance(col_name, list|tuple):
            #temp = []
            #for item in col_name:
            #    temp.extend(self._column_item(cols, col_name=item))
            #1 / 0
            #cols = temp
            cols = [self._column_item(cols, col_name=item)
                    for item in col_name]
        else:
            raise IOError(f"column name : {col_name} not valid")
        #
        # remove blank at the end
        #idx = 0
        for idx, col in enumerate(cols):
            for x, item in enumerate(col[::-1]):
                if item:
                    #idx = x
                    temp = cols[idx][:-x]
                    #cols[idx] = cols[idx][:-x]
                    cols[idx] = np.array(temp).reshape(len(temp),1)
                    break
                
        #
        #cols = cols[:-idx]
        #xxx = np.array(cols).reshape(len(cols),1)
        #return np.array(cols).reshape(len(cols),1)
        return np.array(cols)
    #
    def _column_item(self, cols: list, col_name: str|int):
        """ """
        numbers = re.findall('[0-9]+', col_name)
        if numbers:
            row, col = utility_address2index(col_name)
            cols = cols[col - 1][row - 1:]
        else:
            col_number = utility_columnletter2num(col_name)
            try:
                cols =  self._column_number(cols, col_number=col_number)
            except IOError:
                cols = self._column_search(cols, col_name=col_name)
        return cols
    #
    def _column_search(self, cols: list, col_name: str|int):
        """ """
        for idx, item in enumerate(cols):
            if col_name in item:
                col = idx
                row = item.index(col_name) + 1
                return cols[col][row:]
        #
        raise IOError(f'cell name {col_name} not found')
    #
    def _column_number(self, cols: list, col_number: int):
        """ """
        col = col_number - 1
        if col_number <  16_384:
            for row, item in enumerate(cols[col]):
                if item :
                    return cols[col][row:]
        #
        raise IOError(f'number of cols exced maximum')
    #
    #
    def _row_search(self, cols: list, col_name: str|int):
        """ """
        cols = list(map(list, zip(*cols)))
        for idx, item in enumerate(cols):
            if col_name in item:
                return cols[idx]
        #
        raise IOError(f'cell name {col_name} not found')
    #
    # -----------------------------------
    #
    def push_column(self):
        """ """
        1 / 0
    #
    # -----------------------------------
    #    
    def skip_rows(self, rows:int):
        """ """
        self._row = rows
#
#
class RowOpsBasic:
    __slots__ = ['_formula', '_columns']

    def __init__(self):
        """ ws : sheet"""
        self._formula = SpreadSheetTool()
    #
    def row_seach(self, row_name: str|int):
        """ """
        rows = self.get_data(skiprows=True)
        # search name 
        flag = None
        for idx, item in enumerate(rows):
            if row_name in item:
                col = idx
                row = item.index(row_name) + 1
                flag = rows[col][row:]
                break
        if not flag:
            raise IOError(f'cell name {row_name} not found')
        return np.array(flag)
    #
    # -----------------------------------
    #    
    def skip_columns(self, cols:int):
        """ """
        self._columns = cols