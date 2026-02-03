# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#from collections import defaultdict
#from dataclasses import dataclass
#from itertools import groupby
from collections import deque
import datetime
#from functools import reduce
from operator import itemgetter

# package imports
from pyweight.utils.textio.print_tree import Tree

from pyweight.wcm.postprocess.project.asset import AssetItemProjectReport
from pyweight.wcm.postprocess.asset import ComponentItemReportProject

from pyweight.alm.process.asset.component import (ComponentAssetItemBasic,
                                                  ComponentItemBasic)
from pyweight.alm.process.asset.assembly import ZoneProjectALM


# ----------------------------------
#
#
class AssetProjectItems(ComponentAssetItemBasic):
    __slots__ = ['_url', '_asset_number',
                 '_project_number']

    def __init__(self, asset_number: int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(asset_number, url=url)
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetComponentItemProject(number,
                                             project_number=self._project_number,
                                             asset_number=self._asset_number,
                                             url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # ---------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return AssetItemProjectReport(asset_number=self._asset_number,
                                      project_number=self._project_number,
                                      url=self._url,
                                      installed=installed)
    #
    #
    # -----------------------------------
    #
    def _groups(self) -> dict:
        """ """
        table = f"SELECT * FROM WeightGroup; "
        groups = self.pull(table, fetchall=True)
        groups = {item[0]: item[1] for item in groups}
        return groups

    #
    # -----------------------------------
    #
    #
    @property
    def tree(self):
        """ """
        table = {'select': deque(['Project.name', 'OrganizationStaff.name',
                                   'WeightGroup.name', 'WeightGroup.number',
                                   'WeightGroupBreakdown.level',
                                   'ProjectPhase.name',
                                   'Asset.name', 'AssetComponent.name',
                                   'Project.description', 'Project.timestamp',
                                   'WeightGroupBreakdown.group_predecessor']),
                 'case': deque([]),
                 'from': deque(['Project']),
                 'inner': deque([('OrganizationStaff', 'OrganizationStaff.number = Project.owner_number'),
                                 ('WeightGroup', 'WeightGroup.project_number = Project.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('ProjectPhase', 'ProjectPhase.project_number = Project.number')]),
                 'where': deque(['WeightGroupPhase.phase_number = ProjectPhase.number']),
                 'and_where': deque([f"Project.number = {self._project_number}",
                                     f"Asset.number = {self._asset_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        data = [[*item[:-1], 0] if item[-1] is None else item
                 for item in data ]

        data = sorted(data, key=itemgetter(-1))

        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        data = list(map(list, zip(*data)))
        cols =['project', 'owner', 'group', 'group_number',
               'level', 'phase',
               'asset', 'component', 'description', 'date',
               'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.group(df, self._url)
#
#
#
class AssetComponentItemProject(ComponentItemBasic):
    __slots__ = ['_url', '_db_name', '_project', '_component',
                 '_component_number', '_weight', '_assembly',
                 '_coordinates', '_gcs', 'LAT', '_region',
                 '_project_number', '_asset_number']

    def __init__(self, component_number: int,
                 asset_number: int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._project_number = project_number
        self._asset_number = asset_number
        self._assembly = ZoneProjectALM(component_number=self._component_number,
                                          project_number=project_number,
                                          asset_number=asset_number,
                                          url=url)
    #
    #
    def report(self, installed: bool = False):
        """ """
        return ComponentItemReportProject(component_number=self._component_number,
                                          asset_number=self._asset_number,
                                          project_number=self._project_number,
                                          url=self._url,
                                          installed=installed)
    #
    #
    # -----------------------------------
    #
    def _groups(self) -> dict:
        """ """
        table = f"SELECT * FROM WeightGroup; "
        groups = self.pull(table, fetchall=True)
        groups = {item[0]: item[1] for item in groups}
        return groups

    #
    # -----------------------------------
    #
    def plot_vista(self, zones: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True, view: bool = True):
        """ """
        return self.assembly.plot_vista(zones, items,
                                        legend, view)
    #
    # -----------------------------------
    #
    @property
    def tree(self):
        """ """
        table = {'select': deque(['Project.name', 'OrganizationStaff.name',
                                  'WeightGroup.name', 'WeightGroup.number',
                                  'WeightGroupBreakdown.level',
                                  'ProjectPhase.name',
                                  'Asset.name', 'AssetComponent.name',
                                  'Project.description', 'Project.timestamp',
                                  'WeightGroupBreakdown.group_predecessor']),
                 'case': deque([]),
                 'from': deque(['Project']),
                 'inner': deque([('OrganizationStaff', 'OrganizationStaff.number = Project.owner_number'),
                                 ('WeightGroup', 'WeightGroup.project_number = Project.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('AssetComponent',
                                  'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('ProjectPhase', 'ProjectPhase.project_number = Project.number')]),
                 'where': deque(['WeightGroupPhase.phase_number = ProjectPhase.number']),
                 'and_where': deque([f"Project.number = {self._project_number}",
                                     f"Asset.number = {self._asset_number}",
                                     f"AssetComponent.number = {self._component_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        data = [[*item[:-1], 0] if item[-1] is None else item
                for item in data]

        data = sorted(data, key=itemgetter(-1))
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        data = list(map(list, zip(*data)))
        cols = ['project', 'owner', 'group', 'group_number',
                'level', 'phase',
                'asset', 'component', 'description', 'date',
                'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.group(df, self._url)
#
#
# ----------------------------------
#
#