# Copyright (c) 2020 xlwrap

# Python stdlib imports
from __future__ import annotations
#from pathlib import Path
import re

# package imports
import numpy as np
from pyweight.utils.xlwrap.wbsystem.pylightxl import (readxl, writexl, Database,
                                                      utility_address2index,
                                                      #utility_columnletter2num,
                                                      utility_index2address)

from pyweight.utils.xlwrap.utils.operations import (get_cell_name,
                                                    get_col_name,
                                                    CellFormulaBasic)

from pyweight.utils.xlwrap.utils.utils import (WorkbookItem, SheetItem, ColumnOpsBasic, 
                                               SheetItemOps, DataFrameBasic, RowOpsBasic)

#from pyweight.utils.xlwrap.utils.operations import SpreadSheetTool
#
#
class WorkbookSystem(WorkbookItem):
    __slots__ = ['_wb_name', '_wb_path', '_flag', 
                 'units', '_wb', '_ws']

    def __init__(self, wb_name: str):
        """
        """
        super().__init__(wb_name)
        self._wb = readxl(self._wb_path)
        self._ws = Sheets(self._wb)
    #
    #
    def save(self, wb_name:str|None =None):
        """ """
        if not wb_name:
            wb_name = "copy_" + self._wb_name
        writexl(db=self._wb, fn=wb_name)
#
#
class Sheets(SheetItem):
    __slots__ = ['units', '_wb', '_cells']

    def __init__(self, wb: Database)->None:
        """
        """
        self._wb = wb
        #self._cells = xlCells()
    #
    def __getitem__(self, ws_name: str)->SheetOps:
        """
        """
        s_name = self.ws_names
        if ws_name in s_name:
            return SheetOps(self._wb, ws_name)
        else:
            raise IOError(f"sheet {ws_name} not found")
    #
    #def __setitem__(self, ws_name: str, value) -> None:
    #    """
    #    """
    #    pass
    #
    @property
    def ws_names(self)->list[str]:
        """ get sheet names"""
        return self._wb.ws_names
#
#
class SheetOps(SheetItemOps):
    __slots__ = ['_wb', '_ws_name',
                 '_df', '_formula']

    def __init__(self, wb, ws_name: str):
        """ ws : sheet"""
        super().__init__(wb, ws_name)
        self._df = DataFrameOps(wb=self._wb, ws_name=self._ws_name)
        self._formula = CellFormula(wb=self._wb, ws_name=self._ws_name)
    #
    #
    def __setitem__(self, cell_name:float|int|str|tuple, 
                    value:int|float|str|tuple|list) -> None:
        """
        """
        # if re.search(r"\:", cell_name):
        # tokens = re.split(r'[:]', cell_name)
        # row_i, col_i = utility_address2index(tokens[0])
        # row_j, col_j = utility_address2index(tokens[1])
        # for i in range(row_i, row_j+1):
        #    for j in range(col_i, col_j+1):
        #        self._wb.ws(ws=self._ws_name).update_index(row=i, col=j, val=value)
        if isinstance(value, list):
            row_i, col_j = utility_address2index(cell_name)
            columns = len(value)
            if isinstance(value[0], list):
                rows =  len(value[0])
                for j in range(columns):  # columns
                    for i in range(rows):  # rows
                        print('---', i)
                        self._wb.ws(ws=self._ws_name).update_index(row=row_i + i,
                                                                   col=col_j + j,
                                                                   val=value[j][i])
            else:
                for j in range(columns):  # columns
                    self._wb.ws(ws=self._ws_name).update_index(row=row_i,
                                                               col=col_j + j,
                                                               val=value[j])
        else:
            #row, cname = utility_address2index(cell_name)
            #self._wb.ws(ws=self._ws_name).update_index(row=row, col=cname, val=value)
            cell_name = get_cell_name(cell_name)
            self._wb.ws(ws=self._ws_name).update_address(address=cell_name, val=value)

    #
    def __getitem__(self, cell_name: str):
        """
        """
        if re.search(r"\:", cell_name):
            return self._wb.ws(ws=self._ws_name).range(address=cell_name)
            #
            #tokens = re.split(r'[:]', cell_name)
            #row_i, col_i = utility_address2index(tokens[0])
            #row_j, col_j = utility_address2index(tokens[1])
            #for i in range(row_i, row_j + 1):
            #    for j in range(col_i, col_j + 1):
            #        #self._wb.ws(ws=self._ws_name).update_index(row=i, col=j, val=value)
            #        self._wb.ws(ws=self._ws_name).index(row=i, col=j)
        else:
            return self._wb.ws(ws=self._ws_name).address(address=cell_name)
            # row_id, col_id = utility_address2index(cell_name)
            # return self._wb.ws(ws=self._ws_name).index(row=row_id, col=col_id)
    #
    @property
    def column(self):
        """ """
        return ColumnOps(self._wb, self._ws_name)
    #
    @property
    def row(self):
        """ """
        return RowOps(self._wb, self._ws_name)
    #
    #
    def key(self, row:int|str|None=None,
            column:int|str|None=None):
        """ """
        #ws_name = self._ws_name
        #
        #if row:
        #    if isinstance(column, str):
        #        
        #
        #if column:
        #    if isinstance(column, str):
        return self._wb.ws(ws=self._ws_name).ssd(keyrows=row, keycols=column)
    #      
    #
    def df_tool(self, index:int|bool=False, header:bool=False,
                dates:None=None):
        """ 
        index : When writing, include or exclude the index by setting it to True or False
        header : When writing, include or exclude the index and series names by setting it to True or False
        dates : 
        """
        return DataFrameOps(wb=self._wb, ws_name=self._ws_name,
                            index=index, header=header)
    #
    #def select(self, columns:str|list):
    #    """ """
    #    print('here')
    #    1/0
#
#
#def get_data(sheet):
#    """ """
#    cell_obj = []
#    for row in sheet.rows:
#        cell_obj.append([])
#        for cell in row:
#            cell_obj[-1].append(cell.value)
#    return cell_obj
#
#
#class xlset:
#    __slots__ = ['_ws']
#
#    def __init__(self, ws):
#        """ ws : sheet"""
#        self._ws = ws
#
#    #
#    #
#    def __setitem__(self, cell_name: str, value: float) -> None:
#        """
#        """
#        self._ws.range(cell_name).value = value
#
#    #
#    def __getitem__(self, cell_name: int):
#        """
#        """
#        return self._ws.range(cell_name).value
#
#
class NewWorkbookSystem:
    __slots__ = ['_wb', '_wb_name']

    def __init__(self, wb_name:str=None):
        """
        """
        self._wb = Database()
        if wb_name:
            self._wb_name = wb_name
    #
    #
    def sheet_active(self, ws_name: str):
        """ """
        self._wb.add_ws(ws=ws_name)
        return xlsetNew(wb=self._wb, ws_name=ws_name)

    #
    def close(self, file_name:str):
        """ """
        #fn = self._wb_name + ".xlsx"
        #fn = os.path.join(self._path, fn)
        #
        file_name = file_name+".xlsx"
        writexl(db=self._wb, fn=file_name)
#
#
class xlsetNew:
    __slots__ = ['_wb', '_ws_name']

    def __init__(self, wb, ws_name: str):
        """ ws : sheet"""
        self._wb = wb
        self._ws_name = ws_name
        #self._col2name = ColumnName()
    #
    #
    def __setitem__(self, cell_name:str|list, value:list|str|int|float) -> None:
        """
        """
        # if re.search(r"\:", cell_name):
        # tokens = re.split(r'[:]', cell_name)
        # row_i, col_i = utility_address2index(tokens[0])
        # row_j, col_j = utility_address2index(tokens[1])
        # for i in range(row_i, row_j+1):
        #    for j in range(col_i, col_j+1):
        #        self._wb.ws(ws=self._ws_name).update_index(row=i, col=j, val=value)
        if isinstance(value, list):
            if isinstance(cell_name, tuple):
                col_j = cell_name[0]
                row_i = cell_name[1]
            else:
                row_i, col_j = utility_address2index(cell_name)
            columns = len(value)
            if isinstance(value[0], list):
                rows =  len(value[0])
                for j in range(columns):  # columns
                    for i in range(rows):  # rows
                        #print('---', i)
                        self._wb.ws(ws=self._ws_name).update_index(row=row_i + i, 
                                                                   col=col_j + j,
                                                                   val=value[j][i])                        
            else:
                for j in range(columns):  # columns
                    self._wb.ws(ws=self._ws_name).update_index(row=row_i, 
                                                               col=col_j + j,
                                                               val=value[j])
        #elif isinstance(value, tuple):
        #    self.cell_name(col, row)
        #    
        else:
            self._wb.ws(ws=self._ws_name).update_address(address=cell_name, val=value)

    #
    def __getitem__(self, cell_name: str):
        """
        """
        if re.search(r"\:", cell_name):
            tokens = re.split(r'[:]', cell_name)
            row_i, col_i = utility_address2index(tokens[0])
            row_j, col_j = utility_address2index(tokens[1])
            for i in range(row_i, row_j + 1):
                for j in range(col_i, col_j + 1):
                    self._wb.ws(ws=self._ws_name).update_index(row=i, col=j, val=value)
        else:
            return self._wb.ws(ws=self._ws_name).index(address=cell_name)
            # row_id, col_id = utility_address2index(cell_name)
            # return self._wb.ws(ws=self._ws_name).index(row=row_id, col=col_id)
    #
    #def cell_name(self, column: int, row: int):
    #    """ return cell name"""
    #    col = self._col2name.get_column_name(column)
    #    name = f"{col}{row}".upper()
    #    return name
#
#
class ColumnOps(ColumnOpsBasic):
    __slots__ = ['_wb', '_ws_name', '_row',
                 '_formula']

    def __init__(self, wb, ws_name: str):
        """ ws : sheet"""
        self._wb = wb
        self._ws_name = ws_name
        #self._formula = SpreadSheetTool()
        super().__init__()
    #
    # -----------------------------------
    #
    def __setitem__(self, col_name:float|int|str|tuple, 
                    value:int|float|str|tuple|list) -> None:
        """
        """
        try:
            col_name = get_col_name(col_name)
            row_x, cname = utility_address2index(col_name)
            for x, item in enumerate(value):
                row = row_x + x
                self._wb.ws(ws=self._ws_name).update_index(row=row,
                                                           col=cname,
                                                           val=item)             
        except OSError:
            self._formula[col_name] = value
        
        #if isinstance(col_name, int):
        #    cname = col_name
        #    row_x = 1
        #    for x, item in enumerate(value):
        #        row = row_x + x
        #        self._wb.ws(ws=self._ws_name).update_index(row=row, col=cname, val=item)            
        #
        #elif isinstance(col_name, (list, tuple)):
        #    if isinstance(value[0], (list, tuple)):
        #        if len(value) != len(col_name):
        #            raise IOError('incompatible length')
        #        
        #    for idx, col in enumerate(col_name):
        #        row_x, cname = utility_address2index(col)
        #        #
        #        if isinstance(value[0], (list, tuple)):
        #            for x, item in enumerate(value[idx]):
        #                row = row_x + x
        #                self._wb.ws(ws=self._ws_name).update_index(row=row, col=cname, val=item)
        #        else:
        #            for x, item in enumerate(value):
        #                row = row_x + x
        #                self._wb.ws(ws=self._ws_name).update_index(row=row, col=cname, val=item)                    
        #
        #elif isinstance(col_name, str):
        #    row_x, cname = utility_address2index(col_name)
        #    #numbers = re.findall('[0-9]+', col_name)
        #    #if numbers:
        #    #    row_x, cname = utility_address2index(col_name)
        #    #    #row, cname
        #    #else:
        #    #    cname = utility_columnletter2num(col_name)
        #    #    row_x = 1
        #    for x, item in enumerate(value):
        #        row = row_x + x
        #        self._wb.ws(ws=self._ws_name).update_index(row=row, col=cname, val=item)            
        #
        #else:
        #    raise IOError(f"column name : {col_name} not valid")
        #
        #self._wb.range(col_name).value = value
    #
    def __getitem__(self, col_name:int|str):
        """
        """
        try:
            data = self.pull_column(col_name)
        except OSError:
           data = self._formula[col_name]
        
        return np.array(data)
        #cols = list(self._wb.ws(ws=self._ws_name).cols)
        #cols = self.get_data()

        #if isinstance(col_name, int):
        #    return self._wb(ws=self._ws_name).col(col=col_name)
        #
        #else:
        #    data = list(map(list, zip(*cols)))
        #    for idx, item in enumerate(data):
        #        if col_name in item:
        #            row = idx + 1
        #            col = item.index(col_name)
        #            cols = cols[col][row:]
        #            return np.array(cols)
        
        #elif isinstance(col_name, str):
        #    numbers = re.findall('[0-9]+', col_name)
        #    if numbers:
        #        row, cname = utility_address2index(col_name)
        #        col = self._wb.ws(ws=self._ws_name).col(col=cname)
        #        col = col[row-1:]
        #        return col
        #    else:
        #        cname = utility_columnletter2num(col_name)
        #        return self._wb.ws(ws=self._ws_name).col(col=cname)
        #
        #else:
        #    raise IOError(f"column name : {col_name} not valid")
    #
    #
    # -----------------------------------
    #    
    def get_data(self, skiprows: bool = True):
        """ """
        data = list(self._wb.ws(ws=self._ws_name).cols)
        row = 0
        if skiprows:
            for idx, item in enumerate(data):
                if any(item):
                    row = idx
                    break
        return data[row:]
#
#
class RowOps(RowOpsBasic):
    __slots__ = ['_wb', '_ws_name', '_formula', '_columns']

    def __init__(self, wb, ws_name: str):
        """ ws : sheet"""
        self._wb = wb
        self._ws_name = ws_name
        super().__init__()
    #
    def __setitem__(self, row_name: str, value: float) -> None:
        """
        """
        try:
            row_name = get_col_name(row_name)
            row_i, col_j = utility_address2index(row_name)
            #
            row = row_i
            for x, item in enumerate(value):
                col = col_j + x
                self._wb.ws(ws=self._ws_name).update_index(row=row,
                                                           col=col,
                                                           val=item)            
        except OSError:
            self._formula[row_name] = value
            
        #if isinstance(row_name, int):
        #    row_i = row_name
        #
        #elif isinstance(row_name, str):
        #    numbers = re.findall('[0-9]+', row_name)
        #    if numbers:
        #        row_i, col_j = utility_address2index(row_name)
        #    else:
        #        col_j = utility_columnletter2num(row_name)
        #        row_i = 1            
        #    
        #else:
        #    raise IOError(f"row name : {row_name} not valid")
        #
        #row = row_i
        #for x, item in enumerate(value):
        #    col = col_j + x
        #    self._wb.ws(ws=self._ws_name).update_index(row=row, col=col, val=item)

    #
    def __getitem__(self, row_name: int):
        """
        """
        try:
            #name = []
            rname = get_col_name(row_name)
            if isinstance(rname, list|tuple):
                start = rname[0]
                end = rname[-1]
                #
                row1, cname1 = utility_address2index(start)
                row2, cname2 = utility_address2index(end)
                #
                col = self._wb.ws(ws=self._ws_name).row(row=row1)
                return np.array(col[cname1-1:cname2])
            else:
                row, cname = utility_address2index(row_name)
                col = self._wb.ws(ws=self._ws_name).row(row=row)
                return np.array(col[cname-1:])
        except OSError:
            try:
                return self.row_seach(row_name)
            except OSError:
                return self._formula[row_name]
        #
        #if isinstance(row_name, int):
        #    return self._wb.ws(ws=self._ws_name).row(row=row_name)
        #
        #elif isinstance(row_name, str):
        #    numbers = re.findall('[0-9]+', row_name)
        #    if numbers:
        #        row, cname = utility_address2index(row_name)
        #        #col = self._wb.ws(ws=self._ws_name).row(row=row)
        #        #return col[cname-1:]
        #    else:
        #        cname = utility_columnletter2num(row_name)
        #        row = 1
        #    #
        #    col = self._wb.ws(ws=self._ws_name).row(row=row)
        #    return col[cname-1:]            
        #else:
        #    raise IOError(f"row name : {row_name} not valid")
        #
    # -----------------------------------
    #    
    def get_data(self, skiprows: bool = True):
        """ """
        data = list(self._wb.ws(ws=self._ws_name).cols)
        row = 0
        if skiprows:
            for idx, item in enumerate(data):
                if any(item):
                    row = idx
                    break
        #
        data = list(map(list, zip(*data[row:])))
        return data
#
#
class DataFrameOps(DataFrameBasic):
    __slots__ = ['_wb', '_ws_name', '_column',
                 '_index', '_header', '_df']

    def __init__(self, wb, ws_name:str,
                 index:int|bool=False, header:bool=False):
        """ ws : sheet"""
        self._wb = wb
        self._ws_name = ws_name
        #self._index = index
        #self._header = header        
        self._column = ColumnOps(self._wb, self._ws_name)
        #self._df = DBframework()
        super().__init__(index=index, header=header)
    #
    #
    def __setitem__(self, cell_name:str|int|tuple, df) -> None:
        """
        """
        cell_name = get_cell_name(cell_name)
        #
        if re.search(r"\:", cell_name):
            1/0
        else:
            # [row, col]
            index = utility_address2index(cell_name)
            for x, (key, value) in enumerate(df._header.items()):
                row = index[0]
                col = index[1] + x
                if self._header:
                    self._wb.ws(ws=self._ws_name).update_index(row=row, 
                                                               col=col, 
                                                               val=value)
                    row += 1
                address = utility_index2address(row, col)
                self._column[address] = df._data[value]
    #
    #
#
#
class CellFormula(CellFormulaBasic):
    __slots__ = ['units', '_wb', '_ws_name', 'tools', 
                 '_wb_write', '_cells', 'cell_tools',
                 '_ws']

    def __init__(self, wb, ws_name:str):
        """
        """
        super().__init__()
        self._wb = wb
        self._ws_name = ws_name
    #
    def to_cell(self, cell_name: str|tuple|list, formula: str):
        """ """
        #print('here')
        cell_name = get_cell_name(cell_name)
        self._wb.ws(ws=self._ws_name).update_address(address=cell_name, val=formula)        
        #1 / 0
#