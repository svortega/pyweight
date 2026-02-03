# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
# from dataclasses import dataclass
# from typing import NamedTuple

# package imports
from pyweight.utils.sqlwrap.main import SQL_basic
from pyweight.database.process.db_new import WCDB_new
#
from pyweight.alm.process.asset.main import Asset, AssetGlobal
from pyweight.alm.process.category import Category, CategoryGlobal
from pyweight.alm.process.branch.main import Branch, BranchGlobal
from pyweight.alm.process.industry import Industry, IndustryGlobal
from pyweight.alm.process.organization import Organization, OrganizationGlobal
from pyweight.alm.process.personnel import Personnel, PersonnelGlobal
from pyweight.alm.process.structure.main import Structure, StructureGlobal




#
class ALM_database:
    # _slots__ = ['_url', '_db_name']

    def __init__(self):
        """
        """
        pass
    #
    @property
    def new(self):
        """ """
        return NewALMdb

    #
    #@property
    #def update(self):
    #    """ """
    #    return UpdateDBmodel

    #
    #
    @property
    def open(self):
        """ """
        return ALMdb
#
#
#
class NewALMdb(WCDB_new):
    __slots__ = ['_url', '_db_name', '_user']
    
    def __init__(self, db_file: str|None=None,
                 url: str|None=None):
        """
        """
        super().__init__(db_file=db_file, url=url)
    #
    #@property
    def setup(self):
        """ """
        return UserALMdb(url=self._url)
#
#
class ALMbasic(SQL_basic):
    __slots__ = ['_url',
                 '_personnel', '_organization',
                 '_industry',  '_facility', '_category',
                 '_structure', '_industry', '_branch']
    def __init__(self, url: str):
        """
        """    
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def personnel(self, items: list|tuple|dict|None = None):
        """ """
        return self._personnel
    
    def staff(self, items: list|tuple|dict|None = None):
        """ """
        return self.personnel(items)
    #
    def organization(self, items: list|tuple|dict|None = None):
        """ """
        return self._organization
    
    def org(self, items: list|tuple|dict|None = None):
        """ """
        return self.organization(items)
    #
    def facility(self, items: list|tuple|dict|None = None):
        """ """
        return self._facility
    
    def asset(self, items: list|tuple|dict|None = None):
        """ """
        return self.facility(items)  
    #
    def structure(self, items: list|tuple|dict|None = None):
        """ """
        return self._structure
    #
    def industry(self, items: list|tuple|dict|None = None):
        """ """
        return self._industry
    
    def field(self, items: list|tuple|dict|None = None):
        """ """
        return self.industry(items)
    #
    def branch(self, items: list|tuple|dict|None = None):
        """ """
        return self._branch
    #
    def category(self, items: list|tuple|dict|None = None):
        """ """
        return self._category
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        1/0    
#
#
#
class ALMdb(ALMbasic):
    __slots__ = ['_url',
                 '_personnel', '_organization',
                 '_industry',  '_facility', '_category',
                 '_structure', '_industry', '_branch']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._organization = Organization(url=self._url)
        self._facility = Asset(url=self._url)
        self._personnel = Personnel(url=self._url)
        self._category = Category(url=self._url)
        self._industry = Industry(url=self._url)
        self._structure = Structure(url=self._url)
        self._branch = Branch(url=url)
    #
    # -----------------------------------
    #
    #
#
#
class UserALMdb(ALMbasic):
    """ """
    __slots__ = ['_url',
                 '_personnel', '_organization',
                 '_industry',  '_facility', '_category',
                 '_structure', '_industry', '_branch']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._personnel = PersonnelGlobal(url=self._url)
        self._organization = OrganizationGlobal(url=url)
        self._industry = IndustryGlobal(url=url)
        self._facility = AssetGlobal(url=url)
        self._structure = StructureGlobal(url=url)
        self._category = CategoryGlobal(url=url)
        self._branch = BranchGlobal(url=url)
    #
    # -----------------------------------
    #
    def personnel(self, items: list|tuple|dict|None = None):
        """ """
        return self._personnel
    #
    def organization(self, items: list|tuple|dict|None = None):
        """ """
        return self._organization
    #
    def industry(self, items: list|tuple|dict|None = None):
        """ """
        return self._industry
    #
    def facility(self, items: list|tuple|dict|None = None):
        """ """
        return self._facility 
    #
    def structure(self, items: list|tuple|dict|None = None):
        """ """
        return self._structure
    #
    def branch(self, items: list|tuple|dict|None = None):
        """ """
        return self._branch
    #
    def category(self, items: list|tuple|dict|None = None):
        """ """
        return self._category    
    #
    # ---------------------------------
    #
#