# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
from random import shuffle
from collections import deque
from operator import itemgetter

# package imports
from pyweight.database.process.db_read import WCDB_read
from pyweight.utils.sqlwrap.main import GeneralSQL
# Process
from pyweight.wcm.process.item.equipment import EquipmentComponentGlobal
from pyweight.wcm.process.asset.zone import AssemblyOrgBasic
from pyweight.wcm.postprocess.project.asset import (AssetProjectReport,
                                                    AssetItemProjectReport)

from pyweight.wcm.process.project.asset import AssetProjectItems

from pyweight.alm.process.asset.main import Asset, AssetItemBasic
from pyweight.alm.process.industry import IndustryAssetProject


from pyweight.utils.textio.print_tree import Tree
#
#
# -----------------------------------
#
class AssetProject(Asset):
    __slots__ = ['_url', '_project_number']

    def __init__(self, project_number:int, url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*', fetchall:bool=True):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset \
                  INNER JOIN WeightGroup ON WeightGroup.asset_number = Asset.number\
                  INNER JOIN Project ON Project.number = WeightGroup.project_number\
                  WHERE Project.number = {self._project_number};"
        return self.pull(table, fetchall=fetchall)
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemProject(number,
                                     project_number=self._project_number,
                                     url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    #def __setitem__(self, name: int|str,
    #                 values: tuple|list|dict|int|str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise f"Item {name} already exist"
    #    except ValueError:
    #        #name = self._labels[idx]
    #        self._asset_push(name, values)
    #
    # -----------------------------------
    #
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return AssetProjectReport(self._project_number,
                                  url=self._url,
                                  installed = installed)
    #
    #
    # -----------------------------------
    #
    def _groups(self)-> dict:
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
                 'and_where': deque([f"Project.number = {self._project_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        data = [[*item[:-1], 0] if item[-1] is None else item
                 for item in data ]

        data = sorted(data, key=itemgetter(-1))

        #data2 = [item for item in data
        #          if item[3] == self._group_number]
        #data3 = [item for item in data
        #         if item[-1] == self._group_number]
        #
        #data4 = []
        #for item3 in data3:
        #    flag = item3[3]
        #    for item in data:
        #        if item[-1] == flag:
        #            data4.append(item)
        #            flag = item[3]
        # update data
        #data3.extend(data4)
        #
        #flag = self._group_number
        #data2 = []
        #for item in reversed(data):
        #    if item[3] == flag:
        #        data2.append(item)
        #        flag = item[-1]
        #
        #data2.extend(data3)
        #data = sorted(data2, key=itemgetter(-1))
        #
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
class AssetItemProject(AssetItemBasic):
    __slots__ = ['_url', '_asset_number', '_project_number',
                 '_component', '_structure', '_industry']

    def __init__(self, asset_number: int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(asset_number, url=url)
        self._project_number = project_number
        self._component = AssetProjectItems(asset_number,
                                            project_number=project_number,
                                            url=url)
        self._industry = IndustryAssetProject(asset_number,
                                             project_number=project_number,
                                             url=url)
    #
    # -----------------------------------
    #
    def _get_asset(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item}\
                  FROM Asset\
                   INNER JOIN WeightGroup on Asset.number = WeightGroup.asset_number\
                   INNER JOIN Project on Project.number = WeightGroup.project_number\
                    WHERE Asset.number = {self._asset_number}\
                    AND Project.number = {self._project_number};"
        row = self.pull(table)
        return row
    #
    # -----------------------------------
    #
    def component(self, items: list|tuple|dict|None = None):
        """ """
        return self._component
    #
    def industry(self, items: list|tuple|dict|None = None):
        """ """
        return self._industry
    #
    # -----------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return AssetItemProjectReport(asset_number=self._asset_number,
                                      project_number=self._project_number,
                                      url=self._url,
                                      installed=installed)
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
    # ----------------------------------
    #
    def plot_vista(self, components: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True,
                   view: bool = True):
        """ """
        import pyvista as pv
        from cycler import cycler
        #
        if not components:
            components = self.component
        else:
            components = {item: self.component[item]
                          for item in components}
            #components = [self._component[x] for x in idx]
        #
        #pv.global_theme.color_cycler = 'default'
        #pl = pv.Plotter()
        #pl.renderer.set_color_cycler(color_list)
        mesh_total = {}
        for name, component in components.items():
            # get assembly
            mesh_total[name] = component.plot_vista(view=False)
        #
        #
        color_list =  ['#1f77b4', '#ff7f0e',
                       '#2ca02c', '#d62728',
                       '#9467bd', '#8c564b',
                       '#e377c2', '#7f7f7f',
                       '#bcbd22', '#17becf',
                       '#9932cc', '#8a2be2',
                       '#ff00ff', '#ff69b4']
        shuffle(color_list)
        #
        colors = cycler('color', color_list)()
        #pv.global_theme.color_cycler = 'default'
        pl = pv.Plotter()
        for key, mesh in mesh_total.items():
            color_step = next(colors)['color']
            for name, item in mesh['zone'].items():
                pl.add_mesh(item,
                            color=color_step,
                            label=name,
                            opacity=0.25)
            #
            for name, item in mesh['equipment'].items():
                pl.add_mesh(item,
                            color='lime',
                            # label=key,
                            opacity=1.0)
            #
            for name, item in mesh['item'].items():
                pl.add_mesh(item,
                            color='red',
                            # label=key,
                            opacity=1.0)
        #
        if legend:
            pl.add_legend()
        #
        pl.show_axes()
        pl.show()
    #
    # -----------------------------------
#
#
# -----------------------------------
#
class AssetSetup(GeneralSQL):
    __slots__ = ['_url', '_asset_push']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item:str = '*'):
        """ """
        table = f"SELECT {item} FROM Asset; "
        return self.pull(table, fetchall=True)    
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return AssetItemComponent(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT Asset.number,  Asset.name, Organization.name,\
                    Asset.timestamp,\
                    OrganizationStaff.name, Asset.description,\
                    Project.name, WeightGroup.name\
                    FROM Asset\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number \
                    INNER JOIN WeightGroup ON WeightGroup.asset_number = Asset.number\
                    INNER JOIN Project ON Project.number = WeightGroup.project_number;"
        # GCS.latitude, GCS.longitude, 
        #  INNER JOIN GCS ON Asset.gcs_number = GCS.number\
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',  'organization', #'latitude', 'longitude',
                'timestamp', 'originator', 'description',
                'project', 'group']
        return  self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
 #
# -----------------------------------
#
class AssetItemComponent(WCDB_read):
    __slots__ = ['_url', '_db_name', '_component',
                 '_asset_number', '_zone', '_weight', '_industry',
                 '_coordinates', '_gcs', 'LAT', '_region']

    def __init__(self, number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = number
        self._component = ComponentAssetItemBasic(asset_number=number,
                                                  url=url)
    #
    # -----------------------------------
    #
    def _get_data(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                  FROM Asset\
                    WHERE Asset.number = {self._asset_number};"
        row = self.pull(table, fetchall=False)
        return row
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        cols = ['number', 'name', 'organization',
                'timestamp', 'originator', 'description']
        return self.db.DataFrame(data, columns=cols)
    #
    # -----------------------------------
    #
    def component(self, items: list|tuple|dict|None = None):
        """ """
        return self._component
    #
#
#
#
class ComponentAssetItemBasic(GeneralSQL):
    __slots__ = ['_url', '_asset_number', '_comp_push']

    def __init__(self, asset_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._asset_number = asset_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item :str = '*'):
        """ """
        table = f"SELECT {item} FROM AssetComponent\
                    WHERE asset_number = {self._asset_number} ;"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ComponentItemOrgBasic(number, url=self._url)
        except ValueError:
            raise IndexError(f' Item: {name} not valid')
    #
# -----------------------------------
#
#
# -----------------------------------
#
class ComponentItemBasic(WCDB_read):
    __slots__ = ['_url', '_component_number',
                 '_component']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number

    #
    # -----------------------------------
    #
    def _pull_asset(self, item: str = '*'):
        """ """
        table = f"SELECT Asset.{item} \
                    FROM Asset, AssetComponent\
                    WHERE AssetComponent.number = {self._component_number} \
                    AND AssetComponent.asset_number = Asset.number;"
        rows = self.pull(table, fetchall=False)
        return rows

    #
    # def _pull_organization(self, number:int|None=None):
    #    """
    #    """
    #    items = self._pull_data(query='Organization',
    #                            number=number,
    #                            timestamp=False)
    #    return OrganizationItem._make(items)
    #
    # -----------------------------------
    #
    #@property
    def component(self):
        """ """
        return self._component

    #
    @property
    def datum(self):
        """ Asset's datum """
        table = f"SELECT datum_number \
                  FROM AssetComponent\
                WHERE AssetComponent.number = {self._component_number};"
        row = self.pull(table, fetchall=False)
        # no trans in Component
        coord = self._coordinate(number=row[0])
        return coord

    #
    @property
    def coordinates(self):
        """
        Component coordinates
        """
        table = f"SELECT coord_number, datum_number \
                  FROM AssetComponent\
                  WHERE number = {self._component_number};"
        row = self.pull(table, fetchall=False)
        #
        # Component shouldn't have transformation?
        return self._coord_system(number=row[0],
                                  transformation=None,
                                  datum=row[1])

    #
    @property
    def asset(self):
        """ """
        data = self._pull_asset()
        return self._asset(number=data[0])

    #
    # ---------------------------------
    #
    def find_zone(self, coordinates: list):
        """ """
        for key, item in self.zone.items():
            if item.isin_zone(coordinates):
                return item.name
        coord = [item.value for item in coordinates]
        raise IOError(f' Zone not found for coord: {coord}')

    #
    # -----------------------------------
    #
    #
    def plot_vista(self, zones: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True, view: bool = True):
        """ """
        return self.zone.plot_vista(zones, items,
                                    legend, view)

    #
    def plot(self, zones: list | tuple | None = None,
             items: bool = True,
             legend: bool = True, view: bool = True):
        """ """
        return self.zone.plot(zones, items, legend, view)

    #
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_item()
        newdata = []
        for item in data:
            asset = self._pull_data(query='Asset',
                                    number=item[2],
                                    timestamp=False)

            org = self._pull_data(query='Organization',
                                  number=asset[3],
                                  timestamp=False)

            staff = self._pull_data(query='OrgResource',
                                    number=item[6],
                                    timestamp=False)

            newdata.append([*item[:2], org[1], asset[1], *item[3:6],
                            staff[1], item[-2], item[-1]])
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'originator', 'timestamp', 'remarks']
        return self.db.DataFrame(newdata, columns=cols)

    #
    # -----------------------------------
    #
    #def report(self):
    #    """ """
    #    return ComponentCurrentItemReport(component_number=self._component_number,
    #                                      url=self._url)
    #
    # -----------------------------------
    #
    #
    def _tree_query(self):
        """ """
        table = {'select': deque(['Asset.number', 'Asset.name',
                                  'AssetComponent.name',
                                  'AssetAssembly.name',
                                  ]),
                 'case': deque([]),
                 'from': deque(['Asset']),
                 'inner': deque([('AssetComponent', 'Asset.number = AssetComponent.asset_number'),
                                 ('AssetAssembly', 'AssetAssembly.component_number = AssetComponent.number'),
                                 # ('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 # ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 # ('ProjectPhase', 'ProjectPhase.project_number = Project.number')
                                 ]),

                 # 'where': deque([f'Asset.number = {self._asset_number}']),
                 'where': deque([f"AssetComponent.number = {self._component_number}"]),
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

        # data = [[*item[:-1], 0] if item[-1] is None else item
        #         for item in data ]

        # data = sorted(data, key=itemgetter(-1))
        #
        data = list(map(list, zip(*data)))
        cols = ['asset_number', 'asset',
                'component', 'assembly',
                # 'description', 'date',
                # 'group_predecessor'
                ]
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.asset(df, self._url)
        #
    # -----------------------------------
    #


#
#
class ComponentItemOrgBasic(ComponentItemBasic):
    __slots__ = ['_url', '_component_number',
                 '_assembly', '_equipment']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        #
        self._equipment = EquipmentComponentGlobal(component_number,
                                                  url=url)
        # TODO: new class?
        self._assembly = AssemblyOrgBasic(component_number,
                                         url=url)
    #
    # ---------------------------------
    #
    def _pull_item(self, item :str ='*'):
        """ """
        # get components
        table = f"SELECT {item} FROM AssetComponent\
                        WHERE number = '{self._component_number}' ;"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # -----------------------------------    
    #
    def assembly(self, items: list|tuple|dict|None = None):
        """ """
        return self._assembly
    #
    def equipment(self, items: list|tuple|dict|None = None):
        """ """
        return self._equipment   
    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT AssetComponent.number,  AssetComponent.name,\
                        Organization.name, Asset.name,\
                        AssetComponent.design, AssetComponent.build_year,\
                        AssetComponent.fabrication_yard, Item.name,\
                        OrganizationStaff.name, AssetComponent.timestamp, AssetComponent.description\
                        FROM AssetComponent\
                        INNER JOIN Item on Item.component_number = AssetComponent.number\
                        INNER JOIN Asset ON Asset.number = AssetComponent.asset_number\
                        INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                        INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                        INNER JOIN OrganizationStaff ON OrganizationStaff.number = Asset.originator_number\
                        INNER JOIN ItemStatus on ItemStatus.item_number = item.number\
                        AND AssetComponent.number = {self._component_number}\
                        AND ItemStatus.flag_installed = 1;"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name', 'organization', 'asset',
                'design', 'build_year', 'fabrication_yard',
                'item', 'originator', 'timestamp', 'description']
        return self.db.DataFrame(data, columns=cols)