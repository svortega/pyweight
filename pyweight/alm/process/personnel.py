# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from dataclasses import dataclass
#from typing import NamedTuple
import datetime

# package imports
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.utils.textio.main import find_keyword
from pyweight.database.utils.db_utils import PushGeneral

from pyweight.database.utils.comms import (ResourceOrg, OrganizationItem,
                                           PersonnelItem)
#
# ----------------------------------
#
class Personnel(GeneralSQL):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item :str = '*'):
        """ """
        table = f"SELECT {item} FROM Personnel;"
        return self.pull(table, fetchall=True)
    #
    #
    def _pull_personnel(self, number: int):
        """ """
        table = f"SELECT * FROM Personnel \
                  WHERE number = {number};"
                  #ORDER BY timestamp DESC LIMIT 1;"
        data = self.pull(table)
        return PersonnelItem._make(data)
    #
    #
    # -----------------------------------
    #
    # -----------------------------------
    #
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return self._pull_personnel(number)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT Personnel.*, \
                  Organization.name, OrganizationStaff.timestamp \
                  FROM Personnel \
                  INNER JOIN OrganizationStaff on OrganizationStaff.personnel_number = Personnel.number\
                  INNER JOIN Organization on OrganizationStaff.organization_number = Organization.number ;"

        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'id', 'name', 'middle_name', 'surname',
                'country', 'email',  'telephone',
                'organization',  'timestamp']
        return  self.db.DataFrame(data, columns=cols)
#
class PersonnelPush(PushGeneral):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _push_item(self, name: str, values: dict):
        """ """
        date = datetime.datetime.now().isoformat()
        newval = {'name': name, 'timestamp': date, }
        for key, item in values.items():
            try:
                keyword = self._staff_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'first_name':
                    newval['first_name'] = item

                case 'middle_name':
                    newval['middle_name'] = item

                case 'last_name':
                    newval['last_name'] = item

                case 'email':
                    newval['email'] = item

                case 'country':
                    newval['country'] = item

                case 'telephone':
                    newval['telephone'] = item

                case 'timestamp':
                    newval['timestamp'] = item
                    #
        cols = list(newval.keys())
        colvalues = list(newval.values())
        self._push_data(table='Personnel',
                        cols=cols, values=colvalues)
    #
    # -----------------------------------
    #
    @staticmethod
    def _staff_keywords(word_in: str):
        """
        """
        key = {"first_name": r"\b((first(_|-|\s*)?)?name)\b",
               "middle_name": r"\b(middle(_|-|\s*)?name)\b",
               "last_name": r"\b(surname|(last|family)(_|-|\s*)?name)\b",
               "country": r"\b(country)\b",
               "email": r"\b(email)\b",
               "telephone": r"\b(telephone|mobile|cell)\b",
               "timestamp": r"\b(timestamp|date)\b",}
        match = find_keyword(word_in, key)
        return match
    #
#
class PersonnelGlobal(Personnel):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._push_staff = PersonnelPush(url=url)
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except:
            return self._push_staff(name, values=values)
    #
    # ---------------------------------
    #
#
# ---------------------------------
#
class StaffOrgPush(PushGeneral):
    __slots__ = ['_url', '_org_number']

    def __init__(self, organization_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._org_number = organization_number
    #
    #
    def _push_item(self, name:str, values: dict):
        """ """
        newval = self.update(name, values)
        #date = datetime.datetime.now().isoformat()
        newval.update({ #'name': name, 'timestamp': date,
                       'organization_number': self._org_number})
        for key, item in values.items():
            try:
                keyword = self._staff_keywords(key)
            except OSError:
                continue
            #
            match keyword:
                case 'personnel':
                    newval['personnel_number'] = item.number

                case 'email':
                    newval['email'] = item

                # case'Organization':
                #    newval['owner'] = item
                #
                # case'timestamp':
                #    newval['timestamp'] = item
        #
        cols = list(newval.keys())
        colvalues = list(newval.values())
        self._push_data(table='OrganizationStaff', cols=cols, values=colvalues)
    # -----------------------------------
    #
    @staticmethod
    def _staff_keywords(word_in:str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "personnel": r"\b(personnel|staff|resource)\b",
               "email": r"\b(email)\b",
               "timestamp": r"\b(timestamp|date)\b",}
        match = find_keyword(word_in, key)
        return match
#
class StaffOrganizationBasic(GeneralSQL):
    __slots__ = ['_url', '_org_number']

    def __init__(self, organization_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._org_number = organization_number
    #
    # -----------------------------------
    #
    #
    def _pull_org_staff(self, number:int):
        """ """
        items = self._pull_data(query='OrganizationStaff',
                                number=number,
                                timestamp=False)
        return items
    #
    #
    def _organization(self, number: int | None=None):
        """
        """
        items = self._pull_data(query='Organization',
                                number=number,
                                timestamp=False)
        return OrganizationItem._make(items)
    #
    def _personnel(self, number: int | None=None):
        """
        Personnel item data
        """
        items = self._pull_data(query='Personnel',
                                number=number,
                                timestamp=False)
        return PersonnelItem._make(items)
    #
    def _staff_org(self, number: int):
        """
        Organization's staff
        """
        rows = self._pull_org_staff(number=number)
        staff = self._personnel(number=rows[2])
        org = self._organization(number=rows[3])
        #
        return ResourceOrg(number=rows[0],
                           name=rows[1],
                           personnel=staff,
                           organization=org[1],
                           email=rows[4],
                           timestamp=rows[-1])
    #
    #
    # -----------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM OrganizationStaff\
                  WHERE organization_number = '{self._org_number}' ;"
        return self.pull(table, fetchall=True)
    #
    #
    def _pull_resource(self, number: int):
        """ """
        data = self._pull_local()
        data = [item for item in data if item[0] == number]
        data = data[0]
        return self._staff_org(number=data[2])
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return self._pull_resource(number)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')

    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_local()
        org = self._organization(number=self._org_number)
        data = [[*item[:-1], org.name] for item in data]
        cols = ['number', 'name',  'email', 'organization']
        return  self.db.DataFrame(data, columns=cols)
    #
#
#
class StaffOrganizationGlobal(StaffOrganizationBasic):
    __slots__ = ['_url', '_org_number']

    def __init__(self, organization_number: int, url: str):
        """
        """
        super().__init__(organization_number, url=url)
        self._push_staff = StaffOrgPush(organization_number, url=url)
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except:
            return self._push_staff(name, values=values)

    #
    # -----------------------------------
    #
#
#
# -----------------------------------
#