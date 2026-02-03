# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations

# package imports
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
from pyweight.database.utils.db_utils import MapGeneralSQL


#
# ---------------------------------
#
class Structure(GeneralSQL):
    __slots__ = ['_url']

    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
        #
        #self._push_type = PushType(url=url)
        #self.new_tables()
    #
    # -----------------------------------
    #
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT {item} FROM Structure;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> StructureItem:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return StructureItem(number, url=self._url)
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
class StructurePush(PushGeneral):
    __slots__ = ['_url', '_cat_number']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        #self._cat_number = category_number
    #
    # -----------------------------------
    #
    def _pull_type(self, item:str='*',
                   fetchall:bool=True):
        """ """
        table = f"SELECT {item} FROM StructureType;"
        data = self.pull(table, fetchall=fetchall)
        return data
    #
    # -----------------------------------
    #
    def _push_type(self, name:str, values: dict):
        """ """
        items = self._pull_type()
        items = {item[1]:item[0] for item in items}
        name = self._classification_keyword(name)
        if name in items:
            return items[name]
        #
        newval = self.update(name, values)
        #for key, item in values.items():
        #    try:
        #        keyword = self._structure_keyword(key)
        #    except IOError:
        #        continue
        #
        #    match keyword:
        #        case 'classification':
        #            newval['name'] = self._classification_keyword(item)
        #        case 'timestamp':
        #            newval['timestamp'] = item
        #        #case _:
        #        #    pass
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='StructureType',
                                 cols=cols, values=col_values)
        #
        return number
    #
    #
    def _push_item(self, name:str, values: dict) -> int:
        """ """
        newval = self.update(name, values)
        #
        for key, item in values.items():
            try:
                keyword = self._structure_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'name':
                    newval['name'] = item
                case 'description':
                    newval['description'] = item
                case 'classification':
                    #class_name = self._classification_keyword(item)
                    type_number = self._push_type(item, values=values)
                    newval['type_number'] = type_number
                case 'operation':
                    newval['operation'] = self._operation_keyword(item)
                case 'timestamp':
                    newval['timestamp'] = item
                #case _:
                #    pass
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='Structure',
                                 cols=cols, values=col_values)        
        #
        return number
    #
    # -----------------------------------
    #
    @staticmethod
    def _structure_keyword(word_in:str) ->str:
        """
        """
        key = {"name": r"\b(name|id)\b",
               "description": r"\b(description|remark|comment)\b",
               "classification": r"\b(classification(s)?|type|category|kind|group)\b",
               "operation": r"\b(operation(s)?|environment|geography(_|-|\s*)?(area|region)?)\b",
               "timestamp": r"\b(timestamp|date)\b"}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _operation_keyword(word_in:str) ->str:
        """
        """
        key = {"offshore": r"\b(offshore)\b",
               "marine": r"\b(marine)\b",
               "aerospace": r"\b(aerospace|aviation|aeronautic(al)?|astronautic(s)?)\b",
               "onshore": r"\b(onshore|land)\b",
               #"operation": r"\b(operation(s)?|environment|geography(_|-|\s*)?(area|region)?\b",
               "timestamp": r"\b(timestamp|date)\b"}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _classification_keyword(word_in:str) ->str:
        """
        """
        key = {"fixed": r"\b(fixed)\b",
               "tlp": r"\b(tlp)\b",
               "spar": r"\b(spar)\b",
               "jackup": r"\b(jack(_|-|\s*)?up)\b",
               "semi": r"\b(semi(_|-|\s*)?(sub(mersible)?)?)\b",
               "floating": r"\b(float(ing|ter))\b",
               "vessel": r"\b(vessel)\b",
               "timestamp": r"\b(timestamp|date)\b"}
        match = find_keyword(word_in, key)
        return match
#
# ---------------------------------
#
class StructureGlobal(Structure):
    __slots__ = ['_url']

    def __init__(self, #category_number: int,
                 url: str|None=None):
        """
        """
        super().__init__(url=url)
        #self._cat_number = category_number
        self._push_structure = StructurePush(url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*', fetchall:bool=True)-> list|tuple:
        """ """
        #table = f"SELECT Structure.{item} FROM Structure\
        #          INNER JOIN CategoryStructure on CategoryStructure.structure_number = Structure.number\
        #          WHERE CategoryStructure.category_number = {self._cat_number};"
        table = f"SELECT {item} FROM Structure ;"
        return self.pull(table, fetchall=fetchall)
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
            self._push_structure(name, values)
    #   
    # ---------------------------------    
#
# ---------------------------------
#
class StructureItem(MapGeneralSQL):
    __slots__ = ['_url', '_structure_number']
    def __init__(self, number:int, url: str|None=None):
        """
        """
        self._structure_number = number
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str='*', fetchall:bool=True)-> tuple:
        """ """
        table = f"SELECT {item} FROM Structure \
                  WHERE number = {self._structure_number};"
        data = self.pull(table, fetchall=fetchall)
        return data
    #
    def _pull_category(self, item:str='*', fetchall:bool=True)-> tuple:
        """ """
        table = f"SELECT StructureType.{item} \
                  FROM Structure, StructureType \
                  WHERE Structure.number = {self._structure_number}\
                  AND Structure.type_number = StructureType.number;"
        data = self.pull(table, fetchall=fetchall)
        return data
    #
    # ---------------------------------
    #
    @property
    def number(self)->int:
        """ """
        return self._structure_number
    #
    @property
    def operation(self) ->str:
        """ """
        items = self._pull_local('operation', fetchall=False)
        #items = [item[0] for item in items]
        return items[0]
    #
    @property
    def category(self) ->str:
        """ """
        items = self._pull_category('name', fetchall=False)
        #items = [item[0] for item in items]
        return items[0]
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        #table = f"SELECT *\
        #          FROM Structure \
        #          WHERE number = {self.number};"
        #data = self.pull(table, fetchall=False)
        data = list(self._pull_local())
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
    # -----------------------------------
    #
#
# ---------------------------------
#