
# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
import datetime
import time
from collections import deque
from operator import itemgetter

# package imports
from pyweight.database.utils.db_utils import PushGeneral
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.wcm.process.asset.zone import AssemblyBasic

from pyweight.wcm.process.asset.zone import ZoneBasic, ZoneComponentProject

from pyweight.wcm.postprocess.asset import (ZoneCurrentReport ,
                                            ComponentItemReportProject)

from pyweight.wcm.process.item.zone import ItemZoneBasic

from pyweight.wcm.process.item.equipment import EquipmentItem

from pyweight.utils.textio.print_tree import Tree

#
# -----------------------------------
#
class AssemblyComponent(AssemblyBasic):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._push_zone = ZonePush(component_number,
                                   url=self._url)
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT {item} FROM AssetAssembly\
                    WHERE component_number = '{self._component_number}';"
        return self.pull(table, fetchall=True)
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
            return ZoneComponentBasic(assembly_number=number,
                                      component_number=self._component_number,
                                      url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid') 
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
            self._push_zone(name, values)
    #
    # ---------------------------------
    #
    #
    # ---------------------------------
    #
#
#
class ZonePush(PushGeneral):
    __slots__ = ['_url', '_db_name',
                 '_component_number']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
    #
    # -----------------------------------
    #
    def _push_item(self, name: str, values: dict) -> int:
        """ """
        newval = self.update(name, values)
        date = datetime.datetime.now().isoformat()
        newval.update({'component_number': self._component_number,
                       'timestamp': date})
        #
        cols = list(newval.keys())
        col_values = list(newval.values())
        number = self._push_data(table='AssetAssembly',
                                 cols=cols, values=col_values)
        return number
#
#
# -----------------------------------
#
class AssemblyBasicALM(GeneralSQL):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number

    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """ """
        table = f"SELECT {item} FROM AssetAssembly\
                    WHERE component_number = '{self._component_number}';"
        return self.pull(table, fetchall=True)

    #
    # ---------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        return ZoneCurrentReport(component_number=self._component_number,
                                 url=self._url,
                                 installed=installed)

    #
    # ---------------------------------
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
    def _pull_df(self):
        """ """
        table = f"SELECT AssetAssembly.*,\
                    Organization.name, Asset.name, AssetComponent.name, OrganizationStaff.name,\
                    Item.name\
                FROM AssetAssembly\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Item on Item.number = AssetAssembly.item_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                AND AssetAssembly.component_number = {self._component_number};"
        data = self.pull(table, fetchall=True)
        return data

    #
    def _get_df(self):
        """ """
        data = self._pull_df()
        cols = ['number', 'name',
                'component_number', 'item_number', 'originator_number',
                'document_number', 'timestamp', 'remarks',
                'organization', 'asset', 'component', 'originator',
                'item']
        dfnew = self.db.DataFrame(data, columns=cols)
        #
        cols = ['number', 'name', 'organization', 'asset', 'component',
                'item', 'originator', 'timestamp', 'remarks']
        return dfnew.select(cols)

    #
    # ---------------------------------
    #
    def plot_vista(self, zones: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True, view: bool = True):
        """ """
        import pyvista as pv
        #
        if not zones:
            zones = self._items
        else:
            idx = [self._labels.index(item) for item in zones]
            zones = [self._items[x] for x in idx]
        #
        mesh = {'zone': {}, 'equipment': {}, 'item': {}, }
        # mesh_item = []
        for idx, number in enumerate(zones):
            name = self._labels[idx]
            zone = self.__getitem__(name)
            # get assembly
            mesh['zone'][name] = zone.get_plot()
            # get asslembly's items
            if items:
                #
                # equipment
                equipment_grp = zone._equipment_group()
                equipments = zone.equipments()
                for key in equipment_grp:
                    equip = equipments[key[0]]
                    # mesh['item'][key[1]] = equip._geometry_mesh(coord=key[1:])
                    mesh['equipment'][key[1]] = equip.plot_vista(legend=False,
                                                                 view=False)
                #
                # items
                items_grp = zone._item_group()
                for key in items_grp:
                    # item = zone.item[key[0]]
                    # mass = item.mass
                    # coord = mass['dry'].CoG
                    # centre = coord[1:4]
                    mesh['item'][key[0]] = pv.Sphere(radius=0.50,
                                                     center=key[1:])
        #
        if view:
            import pyvista as pv
            #
            pv.global_theme.color_cycler = 'default'
            pl = pv.Plotter()
            for name, item in mesh['zone'].items():
                pl.add_mesh(item,
                            label=name,
                            opacity=0.25)
            #
            # Plot equipment
            for name, item in mesh['equipment'].items():
                pl.add_mesh(item,
                            color='lime',
                            name=name,
                            # label=key,
                            opacity=0.50)
            # plot items with no shape
            for name, item in mesh['item'].items():
                pl.add_mesh(item,
                            color='red',
                            name=name,
                            # label=key,
                            opacity=0.50)
                #

            def callback(actor):
                # reset()
                actor.prop.color = 'magenta'
                actor.prop.show_edges = True
                print(f"Picked: {actor.name}")

            #
            pl.enable_mesh_picking(callback, use_actor=True)
            # pl.enable_element_picking(mode=ElementType.MESH,
            #                          picker='volume',
            #                          font_size=10,)
            #
            if legend:
                pl.add_legend()
            #
            pl.show_axes()
            pl.show()
        else:
            return mesh

    #
    def plot_vista2(self, zones: list | tuple | None = None,
                    items: bool = True,
                    legend: bool = True, view: bool = True):
        """ """
        import pyvista as pv
        #
        if not zones:
            zones = self._items
        else:
            idx = [self._labels.index(item) for item in zones]
            zones = [self._items[x] for x in idx]
        #
        pv.global_theme.color_cycler = 'default'
        pl = pv.Plotter()
        # mesh = []
        for idx, number in enumerate(zones):
            name = self._labels[idx]
            zone = self.__getitem__(name)
            # get assembly
            pl.add_mesh(zone.get_plot(),
                        label=name,
                        opacity=0.5)
            # get asslembly's items
            if items:
                for key, item in zone.item.items():
                    pl.add_mesh(item.get_mesh(),
                                # color='green',
                                # label=key,
                                opacity=0.5)
        #
        if legend:
            pl.add_legend()

        if view:
            pl.show_axes()
            pl.show()
        else:
            return pl
            #

    #
    def plot(self, zones: list | tuple | None = None,
             items: bool = True,
             legend: bool = True, view: bool = True):
        """ """
        if not zones:
            zones = self._items
        else:
            idx = [self._labels.index(item) for item in zones]
            zones = [self._items[x] for x in idx]
        #
        import viser as viser
        server = viser.ViserServer()

        for idx, number in enumerate(zones):
            name = self._labels[idx]
            zone = self.__getitem__(name)
            # get assembly
            server = zone.get_shape(server)
            # get asslembly's items
            if items:
                for key, item in zone.item.items():
                    server = item.get_shape(server,
                                            name_flag=False)
        #
        if view:
            print("Server running")
            while True:
                time.sleep(10.0)
        else:
            return server
        #
#
#
class ZoneProjectALM(AssemblyBasicALM):
    __slots__ = ['_url', '_db_name',
                 '_asset_number', '_project_number',
                 '_component_number']

    def __init__(self,  # assembly_number: int,
                 component_number: int,
                 asset_number: int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._asset_number = asset_number
        self._project_number = project_number

    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """ """
        table = f"SELECT AssetAssembly.{item} \
                    FROM AssetAssembly\
                    INNER JOIN AssetComponent ON AssetAssembly.component_number = AssetComponent.number\
                    WHERE AssetAssembly.component_number = '{self._component_number}'\
                    AND AssetComponent.asset_number = {self._asset_number};"
        # INNER JOIN WeightGroup ON WeightGroup.asset_number = AssetComponent.asset_number\
        # AND WeightGroup.asset_number = {self._asset_number}
        # AND WeightGroup.project_number = {self._project_number};"

        data = self.pull(table, fetchall=True)
        # 1 / 0
        return data

    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneComponentProject(assembly_number=number,
                                        component_number=self._component_number,
                                        asset_number=self._asset_number,
                                        project_number=self._project_number,
                                        url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid')

    #

    # ---------------------------------
    #
    def report(self, installed: bool = False):
        """ """
        # return ZoneCurrentReport(component_number=self._component_number,
        #                             url=self._url,
        #                             installed=installed)
        # print('-->')
        return ComponentItemReportProject(component_number=self._component_number,
                                          asset_number=self._asset_number,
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
#
# -----------------------------------
#
class AssemblyOrgBasicALM(AssemblyBasicALM):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)

    #
    # ---------------------------------
    #
    # def _pull_local(self, item:str = '*')-> list|tuple:
    #    """ """
    #    table = f"SELECT {item} FROM Assembly\
    #                WHERE component_number = '{self._component_number}';"
    #    return self.pull(table, fetchall=True)
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int | str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneComponentBasic(assembly_number=number,
                                      component_number=self._component_number,
                                      url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid')
    #
    # ---------------------------------
    #
#
# ---------------------------------
#
#
class ZoneComponentBasic(ZoneBasic):
    __slots__ = ['_url', '_component_number',
                 '_zone_number', '_zone', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 url: str):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        self._item = ItemZoneBasic(assembly_number=assembly_number,
                                   component_number=component_number,
                                   url=self._url)
        #
        self._get_zone()

    #
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = f"SELECT {item} FROM AssemblyItem \
                WHERE number = {self._zone_number} ;"
        #
        rows = self.pull(table, fetchall=True)  #
        # rows = sorted(rows, key=itemgetter(0))
        return rows

    #
    # -----------------------------------
    #
    def _equipment_group(self):
        """ """
        # TODO: CoG in global system?
        # groups2 = groupby(group1, lambda x: x[0])
        #
        table = f"SELECT Equipment.name, item.name,\
                    CoG.x * Mass.unit / SUM(Mass.unit) as cog_x,\
                    CoG.y * Mass.unit / SUM(Mass.unit) as cog_y,\
                    CoG.z * Mass.unit / SUM(Mass.unit) as cog_z\
                    FROM item\
                    INNER JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                    INNER JOIN Equipment ON Equipment.number = ItemEquipment.equipment_number\
                    INNER JOIN ItemMass ON Item.number = ItemMass.item_number\
                    INNER JOIN Mass ON Mass.number = ItemMass.mass_number\
                    INNER JOIN CoG ON CoG.number = Mass.cog_number\
            WHERE Item.assembly_number = {self._zone_number} \
            AND Item.component_number = {self._component_number}\
            GROUP BY Equipment.name;"
        equipment = self.pull(table, fetchall=True)
        equipment = [[step or 0.0 for step in item]
                     for item in equipment]
        #
        return equipment

    #
    def _item_group(self):
        """ """
        # TODO: CoG in global system?
        #
        table = f"SELECT item.name,\
                    CASE\
                        WHEN Mass.datum_number IS NULL\
                            THEN CoG.x \
                            ELSE CoG.x + Coordinate.x \
                        END AS cog_x,\
                    CASE\
                        WHEN Mass.datum_number IS NULL\
                            THEN CoG.y \
                            ELSE CoG.y + Coordinate.y \
                        END AS cog_y,\
                    CASE\
                        WHEN Mass.datum_number IS NULL\
                            THEN CoG.z \
                            ELSE CoG.z + Coordinate.z \
                        END AS cog_z \
            FROM Item\
                LEFT JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                INNER JOIN ItemMass ON Item.number = ItemMass.item_number\
                INNER JOIN Mass ON Mass.number = ItemMass.mass_number\
                INNER JOIN CoG ON CoG.number = Mass.cog_number\
                INNER JOIN Coordinate ON Coordinate.number = Mass.datum_number\
            WHERE Item.assembly_number = {self._zone_number} \
            AND Item.component_number = {self._component_number}\
            AND ItemEquipment.equipment_number IS NULL;"
        items = self.pull(table, fetchall=True)
        items = [[step or 0.0 for step in item]
                 for item in items]
        #
        return items

    #
    # -----------------------------------
    #
    #@property
    def equipments(self):
        """ """
        table = f"SELECT Equipment.name, Equipment.number\
                    FROM item\
                    INNER JOIN ItemEquipment ON Item.number = ItemEquipment.item_number\
                    INNER JOIN Equipment ON Equipment.number = ItemEquipment.equipment_number\
            WHERE Item.assembly_number = {self._zone_number} \
            AND Item.component_number = {self._component_number}\
            GROUP BY Equipment.name;"
        rows = self.pull(table, fetchall=True)
        #
        equipment = {}
        for item in rows:
            equipment[item[0]] = EquipmentItem(number=item[1],
                                               url=self._url)
        #
        return equipment
#
#