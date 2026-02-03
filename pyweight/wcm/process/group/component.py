# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from collections.abc import Mapping
#from dataclasses import dataclass
#from typing import NamedTuple
#import datetime
#from collections import deque
#from operator import itemgetter

# package imports
#
from pyweight.alm.process.asset.component import ComponentItemBasic

from pyweight.wcm.process.asset.zone import AssemblyGroupBasic, AssemblyGroupGlobal
# Utils
from pyweight.utils.sqlwrap.main import GeneralSQL


# -----------------------------------
#
class ComponentGroupBasic(GeneralSQL):
    __slots__ = ['_url', '_asset_number',
                 '_group_number']

    def __init__(self, asset_number: int, group_number :int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
        self._group_number = group_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT AssetComponent.{item} \
                    FROM AssetComponent \
                    INNER JOIN WeightGroupBreakdown ON AssetComponent.number = WeightGroupBreakdown.component_number \
                    INNER JOIN WeightGroup ON WeightGroup.number = WeightGroupBreakdown.group_number \
                      AND AssetComponent.asset_number = {self._asset_number} \
                      AND WeightGroup.number = {self._group_number};"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ComponentItemGroupBasic(component_number=number,
                                           group_number=self._group_number,
                                           url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT AssetComponent.number, AssetComponent.name, \
                        Organization.name, Asset.name,\
                        AssetComponent.design, AssetComponent.build_year,\
                        AssetComponent.fabrication_yard, AssetComponent.timestamp,\
                        OrganizationStaff.name, \
                        AssetComponent.timestamp, AssetComponent.description \
                FROM AssetComponent \
                    INNER JOIN WeightGroupBreakdown ON AssetComponent.number = WeightGroupBreakdown.component_number \
                    INNER JOIN WeightGroup ON WeightGroup.number = WeightGroupBreakdown.group_number \
                    INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                      AND AssetComponent.asset_number = {self._asset_number} \
                      AND WeightGroup.number = {self._group_number};"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'originator', 'timestamp', 'description']
        return self.db.DataFrame(data, columns=cols)
    #
    # ---------------------------------
    #
#
class ComponentGroupGlobal(ComponentGroupBasic):
    __slots__ = ['_url', '_asset_number',
                 '_group_number']

    def __init__(self, asset_number: int, group_number :int, url: str):
        """
        """
        super().__init__(asset_number=asset_number,
                         group_number=group_number,
                         url=url)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ComponentItemGroupGlobal(component_number=number,
                                            group_number=self._group_number,
                                            url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #
    # -----------------------------------
    #
    #
#
# -----------------------------------
#
class ComponentItemGroupBasic(ComponentItemBasic):
    __slots__ = ['_url', '_db_name', '_project', '_component',
                 '_component_number', '_weight', '_group_number', 'zone',
                 '_coordinates', '_gcs', 'LAT', '_region']

    def __init__(self, component_number: int,
                 group_number :int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._group_number = group_number
        self.zone = AssemblyGroupBasic(component_number=component_number,
                                       group_number= group_number,
                                       url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """ """
        # get components
        table = (f"SELECT AssetComponent.{item} \
                    FROM AssetComponent, WeightGroup \
                    WHERE WeightGroup.component_number = AssetComponent.number\
                     AND  AssetComponent.number = {self._component_number}\
                     AND WeightGroup.number = {self._group_number};")
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    #def zone(self):
    #    """ """
    #    return AssemblyProjectBasic(component_number=self._number,
    #                                      group_number= self._group_number,
    #                                      url=self._url)
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT AssetComponent.number, AssetComponent.name, \
                        Organization.name, Asset.name,\
                        AssetComponent.design, AssetComponent.build_year,\
                        AssetComponent.fabrication_yard, AssetComponent.timestamp,\
                        OrganizationStaff.name, AssetComponent.timestamp, AssetComponent.remarks \
                FROM AssetComponent \
                    INNER JOIN WeightGroup ON AssetComponent.number = WeightGroup.component_number \
                    INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                    INNER JOIN OrganizationAsset ON Asset.number = OrganizationAsset.asset_number\
                    INNER JOIN Organization ON Organization.number = OrganizationAsset.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                      AND  AssetComponent.number = {self._component_number} \
                      AND WeightGroup.number = {self._group_number};"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'originator', 'timestamp', 'remarks']
        return self.db.DataFrame(data, columns=cols)
#
class ComponentItemGroupGlobal(ComponentItemBasic):
    __slots__ = ['_url', '_db_name', '_project', '_component',
                 '_component_number', '_weight', '_group_number', 'zone',
                 '_coordinates', '_gcs', 'LAT', '_region']

    def __init__(self, component_number: int,
                 group_number :int, url: str):
        """
        """
        super().__init__(component_number=component_number,
                         url=url)
        self._group_number = group_number
        self.zone = AssemblyGroupGlobal(component_number=component_number,
                                        group_number= group_number,
                                        url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """ """
        # get components
        table = (f"SELECT AssetComponent.{item} \
                    FROM AssetComponent, WeightGroup \
                    WHERE WeightGroup.component_number = AssetComponent.number\
                     AND  AssetComponent.number = {self._component_number}\
                     AND WeightGroup.number = {self._group_number};")
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    #
    #def zone(self):
    #    """ """
    #    return AssemblyProjectGlobal(component_number=self._number,
    #                                      group_number= self._group_number,
    #                                      url=self._url)
#