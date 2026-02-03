# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#import os

# package imports
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.utils.textio.main import find_keyword
from pyweight.database.utils.comms import WeightTypeCase



#
# ----------------------------------
#
class MassType(MapGeneralSQL):
    """ """
    __slots__ = ['_url']
    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT {item} FROM BranchMassType;"
        items = self.pull(table, fetchall=True)
        return items
    #
    # -----------------------------------
    #
    def _get_status(self, number: int):
        """ """
        table = f"SELECT * FROM BranchMassType\
                    WHERE branch_number = {self._branch_number}\
                    AND number = {number};"
        data = self.pull(table, fetchall=False)
        #
        branch = self._pull_branch(number=data[2])
        doc = None
        if data[3]:
            doc = self._pull_document(number=data[4])
        #
        return WeightTypeCase(number=data[0],
                        name=data[1],
                        branch=branch[1], 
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
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        #data = self._pull_local()
        #
        table = f"SELECT BranchMassType.*, Branch.name \
                  FROM IndustryMassType\
                  INNER JOIN Branch ON Branch.number = BranchMassType.branch_number;"
        data = self.pull(table, fetchall=True)        
        #
        cols = ['number', 'name', 'branch_number',
                'document', 'description', 'industry']
        new_db = self.db.DataFrame(data, columns=cols)
        cols = ['number', 'name', 'industry',
                'description']
        return new_db.select(cols)
    #
    # -----------------------------------
    #
#
# ---------------------------------
#
class MassTypeBranchPush(PushGeneral):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._branch_number = branch_number
    #
    #
    def _push_item(self, name:str, values: dict):
        """ """
        newval = self.update(name, values)
        #
        newval.update({'branch_number': self._branch_number,
                       'variable_weight': 0,})
        #
        #if isinstance(values, str):
        #    values = {'description': values}
        #elif isinstance(values, list | tuple):
        #    # TODO: docs
        #    values_new = {'description': values[0]}
        #              #'factor': values[1]}
        #    try:
        #        values_new[values[1]] = True
        #    except IndexError:
        #        pass
        #    values = values_new
        #
        for key, item in values.items():
            try:
                keyword = self._mass_type_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'name':
                    newval['name'] = item
                case 'variable':
                    newval['variable_weight'] = 1
                #case 'description':
                #    newval['description'] = item
                #case 'originator':
                #    originator_number = item.number
        #
        #for key, item in values.items():
        #    try:
        #        keyword = self._mass_type_keywords(key)
        #    except OSError:
        #        continue
        #    #
        #    match keyword:
        #        case 'documents':
        #            # push document items
        #            number = self.push_document(name=name,
        #                                        originator_number=originator_number,
        #                                        items=item)
        #            newval['document_number'] = number
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='BranchMassType',
                        cols=cols, values=col_values)
    #
    # -----------------------------------
    #
    @staticmethod
    def _mass_type_keywords(word_in:str):
        """
        """
        key = {"name": r"\b(name|id|code)\b",
               "variable": r"\b(variable(_|-|\s*)?(weight|mass)?)\b",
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
# ---------------------------------
#
#
# -----------------------------------
#
class MassTypeBranch(MassType):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._branch_number = branch_number
        self._push_mtype = MassTypeBranchPush(branch_number,
                                              url=url)
    #
    # ---------------------------------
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
            self._push_mtype(name, values=values)
    #
    #
    # -----------------------------------
    #
    #

#
# -----------------------------------
#