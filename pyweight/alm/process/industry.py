# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#import datetime
#import os

# package imports
#from pyweight.utils.sqlwrap.main import SQLdb, GeneralSQL
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
from pyweight.database.utils.db_utils import MapGeneralSQL, PushGeneralBasic
#
from pyweight.alm.process.branch.main import Branch
from pyweight.alm.process.category import CategoryIndustry
#
# ---------------------------------
#
class Industry(MapGeneralSQL):
    __slots__ = ['_url', 'branch',]

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self.branch = Branch(url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT {item} FROM Industry;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> IndustryItem:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return IndustryItem(number, url=self._url)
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
        table = f"SELECT Industry.number, Industry.name,\
                         Industry.timestamp, Industry.description\
                  FROM Industry;"
        data = self.pull(table, fetchall=True)        
        cols = ['number', 'name','timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols)    
#
#
# ---------------------------------
#
#
class IndustryPush(PushGeneral):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    #
    def _push_item(self, name:str, values: dict) -> int:
        """ """
        newval = self.update(name, values)
        #
        for key, item in values.items():
            try:
                keyword = self._industry_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'name':
                    newval['name'] = item
                #case 'description':
                #    newval['description'] = item
                #case 'structure':
                #    newval['category_number'] = item
                #case 'timestamp':
                #    newval['timestamp'] = item
                #case _:
                #    pass
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='Industry',
                                 cols=cols, values=col_values)        
        #
        return number
    # -----------------------------------
    #
    @staticmethod
    def _industry_keyword(word_in:str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "description": r"\b(description)\b",
               #"structure": r"\b(structure|type|class(ification)?|group)\b",
               #"originator": r"\b(originator(s)?|user|staff)\b",
               #"documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "timestamp": r"\b(timestamp|date)\b"}
        match = find_keyword(word_in, key)
        return match
#
#
#
class IndustryGlobal(Industry):
    __slots__ = ['_url', '_push_industry']

    def __init__(self, url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._push_industry = IndustryPush(url=url)
    #
    # ---------------------------------
    #
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int|str,
                    values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f" Industry {name} already exist"
        except ValueError:
            self._push_industry(name, values)
    #
    # ---------------------------------
    #
    #
#
#
# ---------------------------------
#
class IndustryAsset(Industry):
    __slots__ = ['_url', '_asset_number']

    def __init__(self, asset_number: int,
                 url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT Industry.{item} \
                  FROM Asset\
                  INNER JOIN AssetIndustry ON Asset.number = AssetIndustry.asset_number\
                  INNER JOIN Industry ON Industry.number = AssetIndustry.industry_number\
                  WHERE Asset.number = {self._asset_number}\
                  ;"
        row = self.pull(table, fetchall=True)
        return row
    #
    # ---------------------------------
    #
#
#
class IndustryAssetProject(Industry):
    __slots__ = ['_url', '_asset_number', '_project_number']

    def __init__(self, asset_number: int,
                 project_number: int,
                 url: str|None=None):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT Industry.{item} \
                  FROM Asset\
                  INNER JOIN AssetIndustry ON Asset.number = AssetIndustry.asset_number\
                  INNER JOIN Industry ON Industry.number = AssetIndustry.industry_number\
                  INNER JOIN WeightGroup ON Asset.number = WeightGroup.asset_number\
                  WHERE Asset.number = {self._asset_number}\
                  AND WeightGroup.project_number = {self._project_number};"
        row = self.pull(table, fetchall=True)
        return row
    #
    # ---------------------------------
    #
#
# ---------------------------------
#
class IndustryItem:
    __slots__ = ['_url', '_industry_number',
                 '_pull', '_push', '_category']
    def __init__(self, industry_number:int, url: str|None=None):
        """
        """
        #1 / 0
        self._industry_number = industry_number
        #self.discipline = DisciplineIndustry(number, url=url)
        #self.weight_status = CodeWeightIndustry(number, url=url)
        #self.mass_type = MassTypeIndustry(number, url=url)
        #
        self._category = CategoryIndustry(industry_number,
                                          url=url)
        #
        self._pull = PullIndustryItem(industry_number,
                                      url=url)
        self._push = PushIndustryItem(industry_number,
                                      url=url)
    #
    # ---------------------------------
    #
    @property
    def name(self):
        """ """
        return self._pull.name
    #
    @property
    def number(self):
        """ """
        return self._industry_number
    #
    #@property
    #def code_status(self):
    #    """ """
    #    return self.weight_status
    #
    #@property
    #def weight_type(self):
    #    """ """
    #    return self.mass_type
    #
    #@property
    def category(self, items: list|tuple|dict|None = None):
        """ """
        if items:
            1/0
        return self._category  
    #
    # ---------------------------------
    #
    @property
    def push_item(self):
        """ """
        return self._push._item
    #
    #@property
    def update_item(self, values:dict):
        """ """
        industry = self._pull._get_industry()
        cat_number = industry[2]
        category = self._pull._get_category(number=cat_number)
        cat_name = category[1]
        match cat_name:
            case 'offshore':
                row_type = self._pull._offshore(cat_number)
                if row_type: # update
                    1/0
                else: # new
                    self._push._offshore(number=cat_number, values=values)
        #return self._push._update_category
    #
    #
    # ---------------------------------
    #
#
class IndustryItemBasic(PushGeneralBasic):
    __slots__ = ['_url', 'number']
    def __init__(self, industry_number:int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._industry_number = industry_number
    # ---------------------------------
    #
    def _get_industry(self, item:str = '*')-> list | tuple:
        """ """
        table = f"SELECT {item} FROM Industry \
                  WHERE number = {self._industry_number};"
        return self.pull(table, fetchall=False)
    #
    def _get_category(self, number:int, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM Category \
                  WHERE number = {number};"
        return self.pull(table, fetchall=False)
    #
    #
    # ---------------------------------
    #
    @property
    def name(self):
        """ """
        data = self._pull_industry()
        return data[1]
#
class PullIndustryItem(IndustryItemBasic):
    __slots__ = ['_url', '_industry_number']
    def __init__(self, industry_number:int, url: str|None=None):
        """
        """
        super().__init__(industry_number, url=url)
    #
    # ---------------------------------
    #
    #
    def _itemx(self, number: int | None=None):
        """ """
        rows = self._pull_data(query='Industry',
                               number=number, timestamp=False)
        #ind_number = rows[0]
        cat_number = rows[2]
        category = self._pull_data(query='Category',
                                   number=cat_number, timestamp=False)
        cat_name = category[1]
        # get asset type
        match cat_name:
            case 'offshore':
                row_type = self._pull_offshore(cat_number)
                if row_type:
                    self.LAT = float(row_type[3])
                    self._coordinates = self._pull_coord(number=row_type[4])
            case _:
                raise NotImplementedError
        #
        #return IndustryItem(number=cat_number, url=self._url)
    #
    def _offshore(self, cat_number:int):
        """ """
        table = f"SELECT * FROM CategoryOffshore \
                    WHERE category_number = '{cat_number}';"
        row = self.pull(table)
        return row
    #
    # ---------------------------------
    #
#
class PushIndustryItem(IndustryItemBasic):
    __slots__ = ['_url', '_industry_number']
    def __init__(self, industry_number:int, url: str|None=None):
        """
        """
        super().__init__(industry_number, url=url)
    #
    # -----------------------------------
    #
    def _update_category(self, values:dict):
        """ """
        1/0
    #
    # ---------------------------------
    #
    def _item(self, values:dict)->int|None:
        """ """
        data = self._get_industry()
        return data[0]
    #
    #
#
#