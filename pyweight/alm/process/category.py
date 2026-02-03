# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass

# package imports
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.utils.sqlwrap.main import SQLdb
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
from pyweight.alm.process.branch.main import BranchCategory
#from pyweight.alm.structure.structure import StructureCategory

# -----------------------------------
#
class Category(MapGeneralSQL):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM Category; "
        return self.pull(table, fetchall=True)    
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str) -> CategoryItem:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return CategoryItem(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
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
    # -----------------------------------
    #
#
#
# -----------------------------------
#
class CategoryPush(PushGeneral):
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
                keyword = self._category_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'name':
                    newval['name'] = item
                case 'description':
                    newval['description'] = item
                #case 'structure':
                #    newval['category_number'] = item
                #case 'timestamp':
                #    newval['timestamp'] = item
                #case _:
                #    pass
        #
        #if name := newval['category_number']:
        #    #name = newval['category_number']
        #    newval['category_number'] = self._push_category(name=name)
        #                                                    #values=values)
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='Category',
                                 cols=cols, values=col_values)
        #
        return number
    #
    # -----------------------------------
    #
    @staticmethod
    def _category_keyword(word_in:str):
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
# -----------------------------------
#
class CategoryGlobal(Category):
    __slots__ = ['_url', '_push_cat']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._push_cat = CategoryPush(url=url)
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
            raise f" Item {name} already exist"
        except ValueError:
            self._push_cat(name, values)
    #
    # ---------------------------------
    #
#
# -----------------------------------
#
class CategoryIndustry(Category):
    __slots__ = ['_url', '_industry_number']

    def __init__(self, industry_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._industry_number = industry_number
        self._push_cat = CategoryPush(url=url)
    #
    # ---------------------------------
    #
    def _push_industry(self, name:str,
                       category_number: int,
                       values: dict):
        """ """
        newval = self._push_cat.update(name, values)
        newval.pop('name')
        newval.update({'industry_number': self._industry_number,
                       'category_number': category_number,})
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        self._push_data(table='IndustryCategory',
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
            number = self._push_cat(name, values)
            self._push_industry(name, number, values=values)
    #
    # ---------------------------------
    #
    #
#
# -----------------------------------
#
class CategoryAssetGlobal(Category):
    __slots__ = ['_url', '_asset_number', '_cat_push']

    def __init__(self, asset_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
        self._cat_push = CategoryAssetPush(asset_number,
                                           url=self._url)
    #
    #
    def __setitem__(self, name: int|str,
                     values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise f"Item {name} already exist"
        except ValueError:
            #name = self._labels[idx]
            self._cat_push(name, values)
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
    # -----------------------------------
    #    
#
# -----------------------------------
#
class CategoryItem(SQLdb):
    __slots__ = ['_url', '_cat_number', '_branch']


    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._cat_number = number
        self._branch = BranchCategory(category_number=number,
                                      url=url)
        #self.structure = StructureCategory(category_number=number,
        #                                   url=url)
    #
    # -----------------------------------
    #
    @property
    def number(self):
        """ """
        return self._cat_number
    #
    # -----------------------------------
    #
    def branch(self, items: list|tuple|dict|None = None):
        """ """
        if items:
            1 / 0
        return self._branch    
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT Category.number, Category.name,\
                         Branch.name AS branch_name,\
                         Structure.name AS structure_name,\
                         Category.timestamp, Category.description\
                  FROM Category \
                  JOIN CategoryBranch ON CategoryBranch.category_number = Category.number\
                  JOIN Branch ON CategoryBranch.branch_number = Branch.number\
                  JOIN CategoryStructure ON CategoryStructure.category_number = Category.number\
                  JOIN Structure ON CategoryStructure.structure_number = Structure.number\
                  WHERE Category.number = {self._cat_number};"
        data = self.pull(table, fetchall=True)        
        cols = ['number', 'name','category', 'structure',
                'timestamp', 'description']
        return  self.db.DataFrame(data, columns=cols) 
    #
    # -----------------------------------
    #    
#
# -----------------------------------
#
class CategoryAssetPush(PushGeneral):
    __slots__ = ['_url', '_db_name',
                 '_asset_number']

    def __init__(self,  asset_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #  
    #
    def _push_item(self, name: str, values: dict)->int:
        """ """
        newval = self.update(name, values)
        #date = datetime.datetime.now().isoformat()
        newval.update({#'timestamp': date,
                       'asset_number':self._asset_number})
        for key, item in values.items():
            try:
                keyword = self._category_keyword(key)
            except IOError:
                continue

            match keyword:
                #case 'structure':
                #    newval['category_number'] = item
                case 'structure':
                    #industry = item
                    category = self._type_keyword(item)
                    newval['type'] = category
                #case 'coordinate':
                #    coord_number = self.push_coordinate(item)
                #    newval['coord_number'] = coord_number
                #case 'timestamp':
                #    newval['timestamp'] = item
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        cat_number = self._push_data(table='Category', cols=cols,
                                     values=col_values)
        #
        values.update({'name': name,})
        number = self._category(cat_number, category, values)
        return number
    #
    def push_GCS(self, values:list|tuple|dict)->int:
        """
        """
        #coordinates = [latitude, longitude]
        newvals = [None, None]
        cols = ['latitude', 'longitude']
        if isinstance(values, list|tuple):
            for idx, item in enumerate(values):
                newvals[idx] = item.value
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = self.get_gcs_keyword(key)
                match keyword:
                    case 'latitude':
                        newvals[0] = item.value
                    case 'longitude':
                        newvals[1] = item.value
                    #case 'units':
                    #    newvals[2] = value
        else:
            raise IOError(' input data not valid')
        #
        lastrowid = self._push_data(table='GCS', cols=cols, values=newvals)
        return lastrowid    
    #
    # -----------------------------------
    #
    def _category(self, number: int,
                  category:str, values:dict)->int:
        """ """
        #structure = self._get_category(number)
        
        match category:
            case 'offshore':
                number = self._offshore(number=number,
                                        values=values)
            case 'onshore':
                raise NotImplementedError            
            case 'marine':
                raise NotImplementedError
            case 'aerospace':
                raise NotImplementedError
            case 'vehicle':
                raise NotImplementedError
            case 'user':
                raise NotImplementedError
            case _:
                raise NotImplementedError(f'Category {category}')            
        #
        return number
    #
    def _offshore(self, number:int, values: dict)->int|None:
        """ """
        newval = {}
        for key, item in values.items():
            try:
                keyword = self._offshore_keyword(key)
            except IOError:
                continue

            match keyword:
                case 'name':
                    newval['name'] = item
                case 'asset_type':
                    newval['asset_type'] = self._offshore_type(item)
                case 'water_depth':
                    newval['water_depth'] = item.value
                #case 'coordinate':
                #    coord_number,  trans_number = self.push_coordinate(item)
                #    newval['coord_number'] = coord_number
                #    #newval['coord_system'] = coord_system
                case 'gcs':
                    gcs_number = self.push_GCS(item)
                    newval['gcs_number'] = gcs_number
        #
        if newval:
            newval.update({'category_number': number, })
            cols = list(newval.keys())
            col_values = list(newval.values())
            number = self._push_data(table='CategoryOffshore', cols=cols,
                                     values=col_values)
            return number
        return None
    #
    # -----------------------------------
    #
    def _get_category(self, number:int, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM Category \
                  WHERE number = {number};"
        return self.pull(table, fetchall=False)      
    #
    @staticmethod
    def _category_keyword(word_in:str):
        """
        """
        key = {#"industry": r"\b(industry)\b",
               #"organization": r"\b(org(anization)?|company)\b",
               "structure": r"\b(structure|type|class(ification)?|group)\b",
               #"gcs": r"\b(g(lobal)?(_|-|\s*)?c(oordinate)?(_|-|\s*)?s(ystem)?)\b",
               #"coordinate": r"\b(coord(inate(s)?)?)\b",
               'timestamp': r'\b(timestamp|date)\b',}
        match = find_keyword(word_in, key)
        return match    
    #
    @staticmethod
    def _type_keyword(word_in:str):
        """
        """
        key = {#"energy": r"\b(oil(_|-|\s*|and|&)?gas|offshore|energy|wind)\b",
               "onshore": r"\b(onshore|land)\b",
               "offshore": r"\b(offshore|subsea)\b",
               "marine": r"\b(marine|vessel|ship|boat|sub(marine)?)\b",
               'aerospace': r'\b((aero)?(space|plane)|air(plane|ship|bus|craft|liner)|jet)\b',
               "vehicle": r"\b(land(_|-|\s*)?vehicle|car(s)?)\b",
               "user": r"\b(user)\b"}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _offshore_keyword(word_in:str):
        """
        """
        key = {#"lat": r"\b(lat|mlw)\b",
               'asset_type': r'\b(asset(_|-|\s*)?type|structure)\b',
               'name': r"\b(name|id)\b",
               'water_depth': r"\b(water(_|-|\s*)?depth)\b",
               "gcs": r"\b(g(lobal)?(_|-|\s*)?c(oordinate)?(_|-|\s*)?s(ystem)?)\b",
               #"coordinate": r"\b(coord(inate(s)?)?|lat|mlw)\b",
               }
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _offshore_type(word_in:str):
        """
        """
        key = {"jacket": r"\b((fixed(_|-|\s*)?)?jacket)\b",
               'tlp': r'\b(t(ension(_|-|\s*)?)?l(eg(_|-|\s*)?)?p(latform(_|-|\s*)?)?)\b',
               'spar': r'\b(spar)\b',
               'fpso': r'\b(fpso)\b',
               'semi': r'\b(semi(submersible)?)\b',}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def get_gcs_keyword(word_in:str):
        """
        """
        key = {"latitude": r"\b(latitude)\b",
               "longitude": r"\b(longitude)\b",
               #"units": r"\b(units)\b",
               }
        match = find_keyword(word_in, key)
        return match
#
#
# xxx
#
#
    