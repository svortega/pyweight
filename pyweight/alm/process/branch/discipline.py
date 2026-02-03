# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#import datetime
#import os

# package imports
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
#
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.database.utils.comms import WeightDiscipline
#from pyweight.utils.sqlwrap.main import GeneralSQL


#
#
class Discipline(MapGeneralSQL):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._branch_number = branch_number

    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM BranchDiscipline \
                  WHERE branch_number = {self._branch_number};"
        return self.pull(table, fetchall=True)
    #
    #
    # -----------------------------------
    #
    def _get_discipline(self, number: int):
        """ """
        idx = self._items.index(number)
        data = self._pull_local()[idx]
        branch = self._pull_branch(number=data[2])
        doc = None
        if data[4]:
            doc = self._pull_document(number=data[4])
        #
        return WeightDiscipline(number=data[0],
                                name=data[1],
                                branch=branch[1], 
                                code=data[3],
                                description=data[-1],
                                documentation=doc,
                                )
    #   
    # -----------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return self._get_discipline(number)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_local()
        #
        table = f"SELECT IndustryDiscipline.*,  Industry.name\
                  FROM IndustryDiscipline \
                  INNER JOIN Industry ON Industry.number = IndustryDiscipline.industry_number\
                  AND Industry.number = {self._industry_number};"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'industry_number',
                'distribution', 'document', 'description', 'industry']
        new_db = self.db.DataFrame(data, columns=cols)
        cols = ['number', 'name', 'industry',
                'distribution', 'description']        
        return new_db.select(cols)
    #    
    # -----------------------------------
    #    
#
# ---------------------------------
#
class DisciplineBranchPush(PushGeneral):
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
        #originator_number = None
        newval.update({'branch_number': self._branch_number, })

        #if isinstance(values, str):
        #    newval['description'] = values
        #elif isinstance(values, list | tuple):
        #    # [description, originator, documents]
        #    templist = [None, None, None]
        #    for idx, item in enumerate(values):
        #        templist[idx] = item
        #    #
        #    newval['description'] = templist[0]
        #    if templist[2]:
        #        originator_number = templist[1].number
        #        number = self.push_document(name=name,
        #                                    originator_number=originator_number,
        #                                    items=templist[2])
        #        newval['document_number'] = number
        #elif isinstance(values, dict):
        #    for key, item in values.items():
        #        try:
        #            keyword = self._discipline_keywords(key)
        #        except OSError:
        #            continue
        #        #
        #        match keyword:
        #            # case'code':
        #            #    newval['code'] = item
        #            case 'description':
        #                newval['description'] = item
        #            case 'originator':
        #                originator_number = item._asset_number
        #            case 'documents':
        #                # push document items
        #                number = self.push_document(name=name,
        #                                            originator_number=originator_number,
        #                                            items=item)
        #                newval['document_number'] = number
        #            # case'timestamp':
        #            #    newval['timestamp'] = item
        #else:
        #    raise IOError(f' Item: {values} not valid')
        #
        cols = list(newval.keys())
        newvals = list(newval.values())
        self._push_data(table='BranchDiscipline',
                        cols=cols, values=newvals)
    #
    # ---------------------------------
    #
    def _push_branch(self, discipline_number, values):
        """ """
        #newval = self.update(name, values)
        values.pop('name')
        values.update({'branch_number': self._branch_number,
                       'discipline_number': discipline_number,})
        #
        cols = list(values.keys())
        col_values = list(values.values())
        self._push_data(table='BranchDiscipline',
                        cols=cols, values=col_values)
    #
    # -----------------------------------
    #
    @staticmethod
    def _discipline_keywords(word_in:str):
        """
        """
        key = {"name": r"\b(name|id|code)\b",
               "description": r"\b(description)\b",
               "originator": r"\b(originator(s)?|user|staff|owner)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b"}
        match = find_keyword(word_in, key)
        return match
#
#
# ---------------------------------
#
#
class DisciplineBranch(Discipline):
    __slots__ = ['_url', '_branch_number']

    def __init__(self, branch_number: int, url: str):
        """
        """
        super().__init__(branch_number, url=url)
        #self._branch_number = branch_number
        self._push_discipline = DisciplineBranchPush(branch_number,
                                                     url=url)
    #
    # -----------------------------------
    #
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except:
            return self._push_discipline(name=name, values=values)
    #
    # -----------------------------------
    #
#
#
# ----------------------------------
#
#
class DisciplineGlobal(Discipline):
    """ """
    __slots__ = ['_url']
    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    #def _pull_local(self, item:str = '*')-> list|tuple:
    #    """ """
    #    table = f"SELECT {item} FROM IndustryDiscipline ;"
    #    return self.pull(table, fetchall=True)
    #
    # -----------------------------------
    #
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        #data = self._pull_local()
        #
        table = f"SELECT IndustryDiscipline.*,  Industry.name\
                  FROM IndustryDiscipline \
                  INNER JOIN Industry ON Industry.number = IndustryDiscipline.industry_number;"
        data = self.pull(table, fetchall=True)        
        #
        cols = ['number', 'name', 'industry_number',
                'distribution', 'document', 'description', 'industry']
        new_db = self.db.DataFrame(data, columns=cols)
        cols = ['number', 'name', 'industry',
                'distribution', 'description']        
        return new_db.select(cols)