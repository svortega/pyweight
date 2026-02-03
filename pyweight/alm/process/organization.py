# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from dataclasses import dataclass

# package imports
from pyweight.database.utils.db_utils import PushGeneral
#
from pyweight.utils.sqlwrap.main import SQLdb, GeneralSQL
from pyweight.utils.textio.main import find_keyword
#
from pyweight.alm.process.asset.main import AssetOrgBasic
from pyweight.alm.process.personnel import (StaffOrganizationGlobal,
                                            StaffOrganizationBasic)

#
class Organization(GeneralSQL):
    __slots__ = ['_url', 'db']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Organization.{item} FROM Organization ;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return OrgItemBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')

    #
    # ---------------------------------
    #
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_local()
        cols = ['number', 'name', 'country', 'address',
                'contact', 'email', 'telephone', 'description']
        return  self.db.DataFrame(data, columns=cols)
#
#
class OrganizationGlobal(Organization):
    __slots__ = ['_url', 'db', '_item_push']  # '_labels',

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._item_push = OrgPush(url=url)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return OrgItemGlobal(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')    
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except:
            return self._item_push(name=name, values=values)
#
#
class OrganizationProject(Organization):
    __slots__ = ['_url', 'db', '_project_number']

    def __init__(self, project_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT Organization.{item}, \
                         Asset.name, Project.name, WeightGroup.name \
                  FROM Organization \
                  INNER JOIN AssetOrganization ON Organization.number = AssetOrganization.organization_number\
                  INNER JOIN Asset ON Asset.number = AssetOrganization.asset_number\
                  INNER JOIN WeightGroup ON Asset.number = WeightGroup.asset_number\
                  INNER JOIN Project ON Project.number = WeightGroup.project_number\
                  WHERE Project.number = {self._project_number}\
                  ;"
        local = self.pull(table, fetchall=True)
        return local
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_local()
        cols = ['number', 'name', 'country', 'address',
                'contact', 'email', 'telephone', 'description',
                'asset', 'project', 'group']
        return  self.db.DataFrame(data, columns=cols)
#
# -----------------------------------
#
class OrgPush(PushGeneral):
    __slots__ = ['_url', '_db_name']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    #
    def _push_item(self, name:str, values: dict):
        """ """
        newval = self.update(name, values)
        #date = datetime.datetime.now().isoformat()
        #newval= {'name': name, 'timestamp': date,}
        for key, item in values.items():
            try:
                keyword = self._organization_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'name':
                    newval['name'] = item
                    
                case 'email':
                    newval['email'] = item
                
                case 'country':
                    newval['country'] = item
                
                case 'address':
                    newval['address'] = item
                
                case 'contact':
                    newval['contact'] = item
                
                case 'telephone':
                    newval['telephone'] = item
                
                #case 'description':
                #    newval['description'] = item
                
                #case 'timestamp':
                #    newval['timestamp'] = item                 
        #
        cols = list(newval.keys())
        colvalues = list(newval.values())
        self._push_data(table='Organization',
                        cols=cols, values=colvalues)
    #
    # -----------------------------------
    #
    @staticmethod
    def _organization_keywords(word_in:str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               #"description": r"\b(description)\b",
               "country": r"\b(country)\b",
               "address": r"\b(address)\b",
               "contact": r"\b(contact)\b",
               "email": r"\b(email)\b",
               "telephone": r"\b(telephone|mobile|cell)\b", 
               #"timestamp": r"\b(timestamp|date)\b",
               #"originator_number": r"\b(originator|staff|personnel)\b",
               #"document": r"\b(document|report(s)?)\b",
               }
        match = find_keyword(word_in, key)
        return match     
#
# -----------------------------------
#
#
class OrgItemBasic(SQLdb):
    __slots__ = ['_url', '_org_number',
                 '_resource',] # 'facility', 

    def __init__(self, organization_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._org_number = organization_number
        # Basic
        self._resource = StaffOrganizationBasic(organization_number,
                                                url=url)
        self._facility = AssetOrgBasic(organization_number,
                                       url=url)
    #
    #
    # -----------------------------------
    #
    @property
    def number(self):
        """ """
        return self._org_number
    #
    @property
    def name(self):
        """ """
        data = self._pull_item(item='name')
        return data
    #
    # ---------------------------------
    #
    def _pull_item(self, item:str = '*',
                   fetchall: bool = True):
        """ """
        table = f"SELECT Organization.{item} FROM Organization \
                  WHERE number = {self._org_number} ;"
        return self.pull(table, fetchall=fetchall)
    #
    # -----------------------------------
    #
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        #data = self._pull_item()
        table = f"SELECT Organization.*, OrganizationStaff.name \
                  FROM Organization \
                  INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number \
                  AND Organization.number = {self._org_number} ;"

        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'country', 'address',
                'contact', 'email', 'telephone', 'description', 'originator']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
    def asset(self):
        """ """
        return self._facility
    
    def facility (self):
        """ """
        return self._facility    
    #
    #
    def resource(self, items: list|tuple|dict|None = None):
        """ """
        return self._resource
    
    def personnel(self, items: list|tuple|dict|None = None):
        """ """
        return self.resource(items)
    
    def staff(self, items: list|tuple|dict|None = None):
        """ """
        return self.resource(items)
    #
    # -----------------------------------
    #
#
#
class OrgItemGlobal(OrgItemBasic):
    __slots__ = ['_url',  '_org_number',
                 '_resource',] # '_facility', 

    def __init__(self, organization_number: int, url: str):
        """
        """
        super().__init__(organization_number, url=url)
        # Global
        self._resource = StaffOrganizationGlobal(organization_number,
                                                url=url)
        #self._facility = AssetOrganizationGlobal(organization_number,
        #                                        url=url)
    #
    # -----------------------------------
    #
    
#
# ----------------------------------
#
#
