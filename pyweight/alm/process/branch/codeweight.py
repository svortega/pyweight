# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#import os

# package imports
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.database.utils.comms import StatusWeight



#
# ----------------------------------
#
class CodeWeight(MapGeneralSQL):
    """ """
    __slots__ = ['_url']
    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM BranchCodeWeight\
                    WHERE branch_number = {self._branch_number};"
        items = self.pull(table, fetchall=True)
        return items
    #
    # ---------------------------------
    #
    def _get_status(self, number: int):
        """ """
        idx = self._items.index(number)
        data = self._pull_local()[idx]        
        #
        branch = self._pull_branch(number=data[2])
        doc = None
        if data[4]:
            doc = self._pull_document(number=data[4])
        #
        return StatusWeight(number=data[0],
                            name=data[1],
                            branch=branch[1], 
                            code=data[3],
                            factor=data[4],
                            description=data[-1],
                            documentation=doc)
    #    
    # -----------------------------------
    #
    def __getitem__(self, name: int | str) -> tuple:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return self._get_status(number)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        1 / 0
        #
        table = f"SELECT BranchCodeWeight.*, Branch.name \
                  FROM BranchCodeWeight\
                  INNER JOIN Branch ON Branch.number = BranchCodeWeight.branch_number\
                  WHERE Branch.number = {self._branch_number};"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'industry_number',
                'factor', 'document', 'description', 'industry']
        new_db = self.db.DataFrame(data, columns=cols)
        cols = ['number', 'name', 'industry',
                'factor', 'description']
        return new_db.select(cols)
    #
    # -----------------------------------
    #
#
#
# ---------------------------------
#
class CodeWeightBranchPush(PushGeneral):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._branch_number = branch_number
    #
    #
    def _push_item(self, name:str, values: dict) -> int:
        """ """
        newval = self.update(name, values)
        #
        newval.update({'factor': 1.0,
                       'branch_number': self._branch_number
                       })
        #
        #if isinstance(values, str):
        #    values = {'description': values}
        #elif isinstance(values, list | tuple):
        #    # TODO: docs
        #    values = {'description': values[0],
        #              'factor': values[1]}
        #
        for key, item in values.items():
            try:
                keyword = self._status_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'name':
                    newval['name'] = item
                case 'factor':
                    newval['factor'] = item
                #case 'description':
                #    newval['description'] = item
                #case 'originator':
                #    originator_number = item.number
        #
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='BranchCodeWeight',
                        cols=cols, values=col_values)
        #
        return number
    #
    #
    # -----------------------------------
    #
    @staticmethod
    def _status_keywords(word_in:str):
        """
        """
        key = {"name": r"\b(name|id|code)\b",
               "factor": r"\b(factor)\b",
               "description": r"\b(description)\b",
               "originator": r"\b(originator(s)?|user|staff|owner)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b"}
        match = find_keyword(word_in, key)
        return match
    #
    # ----------------------------------
    #
#
#
#
# -----------------------------------
#
class CodeWeightBranch(CodeWeight):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._branch_number = branch_number
        self._push_wcode = CodeWeightBranchPush(branch_number,
                                                url=url)
    #
    # ---------------------------------
    #
    #
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f"Item {name} already exist"
        except ValueError:
            self._push_wcode(name, values=values)
    #
    #
    # -----------------------------------
    #
#
# -----------------------------------
#