# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
from collections import deque
#from collections.abc import Mapping
#from dataclasses import dataclass
#import datetime
#from operator import itemgetter
#import time



# package imports
from pyweight.database.utils.db_utils import PushItemGeneral
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.textio.main import find_keyword
#from pyweight.wcm.process.asset.zone import AssemblyBasic, ZoneBasic
from pyweight.wcm.process.item.main import ItemBasic
from pyweight.wcm.postprocess.item import (ItemCurrentZoneResult,
                                           ItemZoneResult)
from pyweight.wcm.postprocess.asset import ZoneProjectItemReport

from pyweight.utils.textio.print_tree import Tree

#
#
#
# ----------------------------------
#
class ItemZoneProject(GeneralSQL):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_group_number', '_assembly_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 group_number: int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._assembly_number = assembly_number
        self._group_number = group_number
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT Item.{item} \
                  FROM Item\
                  INNER JOIN WeightGroupBreakdown ON Item.component_number = WeightGroupBreakdown.component_number \
                  INNER JOIN WeightGroup ON WeightGroup.number = WeightGroupBreakdown.group_number \
                  AND Item.assembly_number = {self._assembly_number} \
                  AND WeightGroup.number = {self._group_number};"
        #
        #
        #table = f"SELECT Item.{item} \
        #            FROM Item, WeightGroup, WeightGroupItem\
        #            WHERE Item.number = WeightGroupItem.item_number\
        #            AND WeightGroup.number = WeightGroupItem.group_number \
        #            AND WeightGroup.component_number = {self._component_number} \
        #            AND Item.assembly_number = {self._assembly_number} \
        #            AND WeightGroup.number = {self._group_number};"
        #
        #
        rows = self.pull(table, fetchall=True)
        return rows

    #
    #
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ItemBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item {name} not valid')

    #
    # -----------------------------------
    #
    # def is_zone(self, coordinates: list) -> bool:
    #    """"""
    #    # corners = np.array(self.item.box_coordinates())
    #    coordinates = np.array([coordinates])
    #    # return bounding_box(coordinates, corners)
    #    zone = self._item.bounding_box(coordinates)
    #    return zone[0]
    #
    ##
    ## -----------------------------------
    ##
    # def plot(self, view: bool = False):
    #    """
    #    """
    #    mesh = self._item.get_plot()
    #    if view:
    #        pl = pv.Plotter()
    #        pl.show_axes()
    #        pl.show()
    #    else:
    #        return mesh
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        #table = f"SELECT Item.*, \
        #                Organization.name, Asset.name, AssetComponent.name,\
        #                 AssetAssembly.name, OrgResource.name\
        #          FROM Item \
        #            INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
        #            INNER JOIN AssetAssembly on AssetAssembly.number = Item.assembly_number\
        #            INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
        #            INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
        #            INNER JOIN Organization on Asset.organization_number = Organization.number\
        #            INNER JOIN OrgResource on OrgResource.organization_number = Organization.number\
        #            INNER JOIN WeightGroup on Item.component_number = WeightGroup.component_number\
        #          AND assembly_number ={self._assembly_number}\
        #          AND WeightGroup.number = {self._group_number};"
        #          #AND ItemStatus.flag_installed = 1;"
        #data = self.pull(table, fetchall=True)
        #
        table = f"SELECT Item.*, \
                         Organization.name, Asset.name, AssetComponent.name,\
                         AssetAssembly.name, OrganizationStaff.name\
                  FROM Item \
                    INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
                    INNER JOIN AssetAssembly on AssetAssembly.number = Item.assembly_number\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN OrganizationAsset ON Asset.number = OrganizationAsset.asset_number\
                    INNER JOIN Organization ON Organization.number = OrganizationAsset.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                    INNER JOIN WeightGroup on Item.component_number = WeightGroup.component_number\
                  AND Item.assembly_number ={self._assembly_number}\
                  AND WeightGroup.number = {self._group_number};"
        data = self.pull(table, fetchall=True)
        #
        #
        #
        #data = self._pull_local()
        #newdata = []
        #for item in data:
        #    component = self._pull_data(query='AssetComponent',
        #                                number=item[2],
        #                                timestamp=False)

        #    asset = self._pull_data(query='Asset',
        #                            number=component[2],
        #                            timestamp=False)

        #    org = self._pull_data(query='Organization',
        #                          number=asset[3],
        #                          timestamp=False)

        #    zone = [None, None]
        #    if item[3]:
        #        zone = self._pull_data(query='AssetAssembly',
        #                               number=item[3],
        #                               timestamp=False)

            # doc = self._pull_data(query='Document',
            #                      number=item[3],
            #                      timestamp=False)

            #staff = self._pull_data(query='OrgResource',
            #                        number=item[8],
            #                        timestamp=False)

        #    newdata.append([*item[:2], org[1], asset[1], component[1],
        #                    zone[1], item[4], item[5], item[-1]])
        #                    #staff[1], item[-1]])
        # gcs = self._pull_GCS(number)
        # data = [[*item[:2], org[1], *item[:2]] for item in data]
        #cols = ['number', 'name', 'organization', 'asset', 'component',
        #        'assembly', 'tag', 'serial_number','timestamp']
        #        #'originator', 'timestamp']
        #return self.db.DataFrame(newdata, columns=cols)
        #
        cols = ['number', 'name',
                'component_number', 'assembly_number',
                'tag', 'serial_number', 'document_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
                #'originator', 'timestamp']
        dfnew = self.db.DataFrame(data, columns=cols)
        #
        cols = ['number', 'name', 'tag', 'serial_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
        return dfnew.select(cols)
    #
#
class ItemZoneProjectGlobal(ItemZoneProject):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number', '_item_push', '_group_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 group_number: int,
                 url: str):
        """
        """
        super().__init__(assembly_number = assembly_number,
                         component_number=component_number,
                         group_number=group_number, 
                         url=url)
        #self._component_number = component_number
        #self._assembly_number = assembly_number
        #self._group_number = group_number
        self._item_push = ZoneItemPush(number=assembly_number,
                                       url=url)

    #
    #
    # -----------------------------------
    #
    def __setitem__(self, name: str,
                    values: tuple | list | dict) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            raise IOError(f"Weight item {name} already exist")
        except ValueError:
            self._item_push.item(name=name, values=values)

    #
    # -----------------------------------
    #
#
# ----------------------------------
#
class ItemZoneBasic(GeneralSQL):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number']

    def __init__(self, assembly_number: int,
                 component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._assembly_number = assembly_number
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT Item.{item} \
                  FROM Item \
                  INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
                WHERE Item.assembly_number = {self._assembly_number}\
                AND Item.component_number = {self._component_number}\
                AND ItemStatus.installed = 1;"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------
    #
    #def __setitem__(self, name: int | str,
    #                values: tuple | list | dict | int | str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise IOError(f"Weight item {name} already exist")
    #    except ValueError:
    #        self._item_push.item(name, values=values)
    #
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ItemBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item {name} not valid')

    #
    #
    # -----------------------------------
    #
    def _tree_query(self):
        """ """
        table = {'select': deque(['Asset.number', 'Asset.name', 
                                  'AssetComponent.name',
                                  'AssetAssembly.name', 
                                  'Item.name']),
                 'case': deque([]),
                 'from': deque(['AssetAssembly']),
                 'inner': deque([('AssetComponent', 'AssetComponent.number = AssetAssembly.component_number'),
                                 ('Asset', 'AssetComponent.asset_number = Asset.number'),
                                 ('Item', 'AssetAssembly.number = Item.assembly_number'),
                                 ('ItemStatus', 'ItemStatus.item_number = Item.number'),
                                 #('ProjectPhase', 'ProjectPhase.project_number = Project.number')
                                 ]),
                 
                 #'where': deque([f'Asset.number = {self._asset_number}']),
                 'where': deque([f'AssetAssembly.number = {self._assembly_number}' ]),
                 'and_where': deque([f"AssetComponent.number = {self._component_number}", 
                                     'ItemStatus.installed = 1']),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        return table
    #
    @property
    def tree(self):
        """ """
        #
        table = self._tree_query()
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        
        #data = [[*item[:-1], 0] if item[-1] is None else item
        #         for item in data ]

        #data = sorted(data, key=itemgetter(-1))        
        #
        data = list(map(list, zip(*data)))
        cols =['asset_number', 'asset', 
               'component', 'assembly', 
               #'description', 'date',
               'item'
               ]
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.item(df, self._url)
    #
    # -----------------------------------
    #
    #
    # -----------------------------------
    #
    def report(self):
        """ """
        return ItemCurrentZoneResult(assembly_number=self._assembly_number,
                                     #component_number=self._component_number,
                                     url=self._url)
    #
    # -----------------------------------
    #
    def _pull_df(self):
        """ """
        table = f"SELECT Item.*, \
                         Organization.name, Asset.name, AssetComponent.name,\
                         AssetAssembly.name, OrganizationStaff.name\
                  FROM Item \
                    INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
                    INNER JOIN AssetAssembly on AssetAssembly.number = Item.assembly_number\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                  AND Item.assembly_number ={self._assembly_number}\
                  AND ItemStatus.flag_installed = 1;"
        data = self.pull(table, fetchall=True)
        return data
    #
    def _get_df(self):
        """ """
        data = self._pull_df()
        cols = ['number', 'name',
                'component_number', 'assembly_number',
                'tag', 'serial_number', 'document_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
                #'originator', 'timestamp']
        dfnew = self.db.DataFrame(data, columns=cols)
        #
        cols = ['number', 'name', 'tag', 'serial_number',
                'organization', 'asset', 'component',
                'assembly',  'originator']
        return dfnew.select(cols)
#
class ItemZoneGlobal(ItemZoneBasic):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number', '_item_push']

    def __init__(self, assembly_number: int,
                 component_number: int, url: str):
        """
        """
        super().__init__(assembly_number, component_number, url=url)
        self._item_push = ZoneItemPush(number=assembly_number,
                                       url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT Item.{item} FROM Item, ItemStatus \
                WHERE assembly_number ={self._assembly_number}\
                AND Item.number = ItemStatus.item_number;"
                #AND ItemStatus.flag_installed = 1;"
        rows = self.pull(table, fetchall=True)
        return rows    
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f" Item {name} already exist")
        except ValueError:
            #self._item_push(name, values=values)
            self._item_push.item(name, values=values)
    #
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ItemBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item {name} not valid')
    #
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return ItemZoneResult(assembly_number=self._assembly_number,
                                     url=self._url,
                                     installed=installed)
    #
    # -----------------------------------
    #
#
#
class ItemZoneProject2(ItemZoneGlobal):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number', '_item_push',
                 '_asset_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 asset_number:int,
                 project_number: int, 
                 url: str):
        """
        """
        super().__init__(assembly_number=assembly_number, 
                         component_number=component_number, 
                         url=url)
        self._project_number = project_number
        self._asset_number = asset_number
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        #table = f"SELECT Item.{item} \
        #          FROM Item \
        #          INNER JOIN WeightGroupItem on Item.number = WeightGroupItem.item_number\
        #          INNER JOIN WeightGroup on WeightGroup.number = WeightGroupItem.group_number\
        #            WHERE Item.assembly_number ={self._assembly_number}\
        #            AND Item.component_number = {self._component_number}\
        #            AND WeightGroup.project_number = {self._project_number}\
        #            AND Item.component_number = {self._component_number};"        
        #
        table = f"SELECT Item.{item} \
                  FROM Item \
                  WHERE Item.assembly_number ={self._assembly_number}\
                  AND Item.component_number = {self._component_number};"
                  #AND Item.number = ItemStatus.item_number;"
                #AND ItemStatus.flag_installed = 1;"
        #
        rows = self.pull(table, fetchall=True)
        return rows
    #    
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return ZoneProjectItemReport(assembly_number=self._assembly_number,
                                     component_number=self._component_number,
                                     project_number=self._project_number,
                                     url=self._url,
                                     installed=installed)
    #
    # -----------------------------------
    #    
#
# ----------------------------------
#
class ZoneItemPush(PushItemGeneral):
    __slots__ = ['_url',
                 '_assembly_number', '_item']

    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._assembly_number = number

    #
    # ----------------------------------
    #
    def _component(self, item: str = '*',
                   fetchall: bool=True):
        """ """
        table = (f"SELECT AssetComponent.{item} \
                   FROM AssetAssembly\
                   INNER JOIN AssetComponent ON AssetAssembly.component_number = AssetComponent.number\
                   AND AssetAssembly.number = {self._assembly_number} ;")
        rows = self.pull(table, fetchall=fetchall)
        return rows
    #
    # -----------------------------------
    #
    def item_setup(self, name: str, newval: dict):
        """ """
        #try:
        #    serial_number = values['serial_number']
        #except KeyError:
        #    serial_number = None
        #
        #newvals = self.update(name, values)
        component = self._component('number', fetchall=False)
        #newvals.update({'component_number': component[0],
        #                'assembly_number': self._assembly_number,
        #                'tag': values['tag'],
        #                'serial_number': serial_number,})
        
        cols=['name', 'component_number', 'assembly_number',
              'originator_number',
              'document_number',
              #'comm_project', 'decomm_project',
              'tag', 'serial_number', 'timestamp',
              #'status_number', 'discipline_number'
              ]
        values=[name, component[0], self._assembly_number,
                newval['originator_number'],
                newval['document_number'],
                #newval['comm_project'], newval['decomm_project'],
                newval['tag'], newval['serial_number'],
                newval['timestamp'],
                #newval['discipline_number']
                ]
        #
        #newvals.pop('description')
        #cols = list(newvals.keys())
        #newval = list(newvals.values())
        #
        item_number = self._push_data(table='Item',
                                      cols=cols,
                                      values=values)
        return item_number
    #
    # ----------------------------------
    #
#
#
def get_zone_keywords(word_in:str):
    """
    """
    key = {"name": r"\b(name|id)\b",
           #"timestamp": r"\b(timestamp|date)\b",
           "email": r"\b(email)\b",}
    match = find_keyword(word_in, key)
    return match
#