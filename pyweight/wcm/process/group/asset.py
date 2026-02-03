# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
#from random import shuffle
#from collections import deque
#from operator import itemgetter

# package imports
#from pyweight.database.db_read import WCDB_read
#from pyweight.utils.sqlwrap.main import GeneralSQL
# Process
#from pyweight.wcm.process.item.equipment import EquipmentComponentGlobal
#from pyweight.wcm.process.asset.zone import AssemblyOrgBasic

# Process
from pyweight.wcm.process.group.component import (ComponentGroupBasic,
                                                  ComponentGroupGlobal)

#from pyweight.wcm.process.project.main import ProjectAssetItem
from pyweight.wcm.process.asset.main import AssetItemBasic


#
# -----------------------------------
#
class AssetItemGroupBasic(AssetItemBasic):
    __slots__ = ['_url', '_db_name', 'component',
                 '_asset_number', '_zone', '_weight', '_industry',
                 '_coordinates', '_gcs', 'LAT', '_region',
                 '_group_number']

    def __init__(self, asset_number: int,
                 group_number:int, url: str):
        """
        """
        self._group_number = group_number
        super().__init__(asset_number, url=url)
        self.component = ComponentGroupBasic(asset_number=asset_number,
                                              group_number=group_number,
                                              url=url)
    #
    # -----------------------------------
    #
    def _asset(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset, WeightGroup \
                    WHERE Asset.number = WeightGroup.asset_number\
                    AND Asset.number = {self._asset_number}\
                    AND WeightGroup.number = {self._group_number};"
        row = self.pull(table, fetchall=False)
        return row
    #
    #
#
class AssetItemGroupGlobal(AssetItemBasic):
    __slots__ = ['_url', '_db_name', 'component',
                 '_asset_number', '_zone', '_weight', '_industry',
                 '_coordinates', '_gcs', 'LAT', '_region',
                 '_group_number']

    def __init__(self, asset_number: int, group_number:int, url: str):
        """
        """
        self._group_number = group_number
        super().__init__(asset_number, url=url)
        self.component = ComponentGroupGlobal(asset_number=asset_number,
                                               group_number=group_number,
                                               url=url)
    #
    # -----------------------------------
    #
    def _asset(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item}, \
                         AssetOrganization.organization_number\
                  FROM Asset, WeightGroup, AssetOrganization \
                    WHERE Asset.number = WeightGroup.asset_number\
                    AND Asset.number = {self._asset_number}\
                    AND WeightGroup.number = {self._group_number}\
                    AND AssetOrganization.asset_number = Asset.number;"
        row = self.pull(table, fetchall=False)
        return row
    #
    #
#
# -----------------------------------
#