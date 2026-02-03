# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#import datetime
#import os

# package imports
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.utils.textio.main import find_keyword
#
from pyweight.alm.process.branch.discipline import DisciplineBranch
from pyweight.alm.process.branch.codeweight import CodeWeightBranch
from pyweight.alm.process.branch.masstype import MassTypeBranch


#
# ---------------------------------
#
class Branch(MapGeneralSQL):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT {item} FROM Branch;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> BranchItem:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return BranchItem(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # ---------------------------------
    #   
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        1 / 0
        table = f"SELECT Category.number, Category.name,\
                         Branch.name AS branch_name,\
                         Structure.name AS structure_name,\
                         Category.timestamp, Category.description\
                  FROM Category \
                  JOIN CategoryBranch ON CategoryBranch.category_number = Category.number\
                  JOIN Branch ON CategoryBranch.branch_number = Branch.number\
                  JOIN CategoryStructure ON CategoryStructure.category_number = Category.number\
                  JOIN Structure ON CategoryStructure.structure_number = Structure.number\
                  ;"
        data = self.pull(table, fetchall=True)        
        cols = ['number', 'name','category', 'structure',
                'timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols)
#
# ---------------------------------
#
class BranchPush(PushGeneral):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    #
    def _push_item(self, name:str, values: dict):
        """ """
        newval = self.update(name, values)
        #
        for key, item in values.items():
            try:
                keyword = self._branch_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'name':
                    newval['name'] = item
                #case 'branch_number':
                #    newval['branch_number'] = item
                #case 'structure':
                #    newval['category_number'] = item
                #case 'timestamp':
                #    newval['timestamp'] = item
                #case _:
                #    pass
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='Branch',
                                 cols=cols, values=col_values)        
        #
        return number
    #
    # -----------------------------------
    #
    @staticmethod
    def _branch_keyword(word_in:str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "category": r"\b(category)\b",
               #"structure": r"\b(structure|type|class(ification)?|group)\b",
               #"originator": r"\b(originator(s)?|user|staff)\b",
               #"documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "timestamp": r"\b(timestamp|date)\b"}
        match = find_keyword(word_in, key)
        return match
#
# ---------------------------------
#
class BranchGlobal(Branch):
    __slots__ = ['_url', '_push_branch']

    def __init__(self,  url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._push_branch = BranchPush(url=url)
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int|str,
                    values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f" Item {name} already exist"
        except ValueError:
            number = self._push_branch(name, values)
        #print('---')
    #
    # ---------------------------------
#
# ---------------------------------
#
class BranchCategory(Branch):
    __slots__ = ['_url', '_push_branch', '_cat_number']

    def __init__(self, category_number: int,
                 url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._cat_number = category_number
        self._push_branch = BranchPush(url=url)
    #
    # ---------------------------------
    #
    def _push_cat(self, name:str, branch_number:int,
                  values:dict):
        """ """
        newval = self._push_branch.update(name, values)
        newval.pop('name')
        newval.update({'category_number': self._cat_number,
                       'branch_number': branch_number,})
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='CategoryBranch',
                        cols=cols, values=col_values)
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int|str,
                    values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f" Item {name} already exist"
        except ValueError:
            number = self._push_branch(name, values)
            self._push_cat(name, number, values=values)
        #print('---')
    #   
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT Branch.{item} \
                  FROM Branch \
                  INNER JOIN CategoryBranch on CategoryBranch.branch_number = Branch.number\
                  WHERE CategoryBranch.category_number = {self._cat_number};"
        return self.pull(table, fetchall=True)
#
# ---------------------------------
#
class BranchItem(MapGeneralSQL):
    __slots__ = [ '_url', '_branch_number',
                 '_discipline','_weight_status', '_mass_type']
    
    def __init__(self, number:int, url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._branch_number = number
        #
        self._discipline = DisciplineBranch(number, url=url)
        self._weight_status = CodeWeightBranch(number, url=url)
        self._mass_type = MassTypeBranch(number, url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*',
                    fetchall: bool=True)-> list|tuple:
        """ """
        table = f"SELECT {item} FROM Branch WHERE number = {self._branch_number};"
        return self.pull(table, fetchall=fetchall)
    #
    # ---------------------------------
    #
    @property
    def number(self):
        """ """
        return self._branch_number
    #
    # ---------------------------------
    #
    def discipline(self, items: list|tuple|dict|None = None):
        """ """
        return self._discipline
    #
    def weight_status(self, items: list|tuple|dict|None = None):
        """ """
        return self._weight_status
    #
    def mass_type(self, items: list|tuple|dict|None = None):
        """ """
        return self._mass_type
    
    def weight_type(self, items: list|tuple|dict|None = None):
        """ """
        return self.mass_type(items) 
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT *\
                  FROM Branch \
                  WHERE number = {self._branch_number};"
        data = list(self.pull(table, fetchall=False))
        #
        # originator
        if data[2]:
            vals = self._pull_org_staff(number=data[2])
            data[2] = vals[1]
        #
        # doc
        if data[3]:
            vals = self._pull_document(number=data[3])
            data[3] = vals[1]
        #
        data = [data]
        #
        cols = ['number', 'name',
                'originator', 'document', 
                'timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols)
    #
#
# ---------------------------------