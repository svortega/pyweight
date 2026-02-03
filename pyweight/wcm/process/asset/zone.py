# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
import time
from collections import deque
from operator import itemgetter

# package imports
from pyweight.database.utils.db_utils import PushGeneral, PushGeneralBasic
from pyweight.utils.sqlwrap.main import  SQLdb, GeneralSQL
from pyweight.wcm.process.item.main import ItemBasic
from pyweight.wcm.process.item.zone import (ItemZoneBasic,
                                            ItemZoneProject, ItemZoneProject2,
                                            ItemZoneProjectGlobal)
from pyweight.wcm.process.item.component import ComponentItem
from pyweight.wcm.process.item.equipment import (EquipmentZoneGlobal,
                                             #EquipmentZoneProject, 
                                                 EquipmentItem)

from pyweight.wcm.postprocess.asset import (ZoneCurrentReport ,
                                            ZoneCurrentItemReport,
                                            ZoneProjectItemReport,
                                            ComponentItemReportProject)

from pyweight.utils.textio.print_tree import Tree
#
import numpy as np
#

#
# -----------------------------------
#
class AssemblyBasic(GeneralSQL):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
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
                                 #('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 #('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 #('ProjectPhase', 'ProjectPhase.project_number = Project.number')
                                 ]),
                 
                 #'where': deque([f'Asset.number = {self._asset_number}']),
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
        
        #data = [[*item[:-1], 0] if item[-1] is None else item
        #         for item in data ]

        #data = sorted(data, key=itemgetter(-1))        
        #
        data = list(map(list, zip(*data)))
        cols =['asset_number', 'asset', 
               'component', 'assembly', 
               #'description', 'date',
               #'group_predecessor'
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
        import pyvista  as pv
        #
        if not zones:
            zones = self._items
        else:
            idx = [self._labels.index(item) for item in zones]
            zones = [self._items[x] for x in idx]
        #
        mesh = {'zone': {}, 'equipment': {}, 'item': {},}
        #mesh_item = []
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
                equipments = zone.equipments
                for key in equipment_grp:
                    equip = equipments[key[0]]
                    #mesh['item'][key[1]] = equip._geometry_mesh(coord=key[1:])
                    mesh['equipment'][key[1]] = equip.plot_vista(legend=False,
                                                                 view=False)
                #
                # items
                items_grp = zone._item_group()
                for key in items_grp:
                    #item = zone.item[key[0]]
                    #mass = item.mass
                    #coord = mass['dry'].CoG
                    #centre = coord[1:4]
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
                #reset()
                actor.prop.color = 'magenta'
                actor.prop.show_edges = True
                print(f"Picked: {actor.name}")
            #
            pl.enable_mesh_picking(callback, use_actor=True)
            #pl.enable_element_picking(mode=ElementType.MESH,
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
class ZoneProject(AssemblyBasic):
    __slots__ = ['_url', '_db_name',
                 '_asset_number', '_project_number',
                 '_component_number']

    def __init__(self, #assembly_number: int,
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
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT AssetAssembly.{item} \
                    FROM AssetAssembly\
                    INNER JOIN AssetComponent ON AssetAssembly.component_number = AssetComponent.number\
                    WHERE AssetAssembly.component_number = '{self._component_number}'\
                    AND AssetComponent.asset_number = {self._asset_number};"
                    # INNER JOIN WeightGroup ON WeightGroup.asset_number = AssetComponent.asset_number\
                    #AND WeightGroup.asset_number = {self._asset_number}
                    #AND WeightGroup.project_number = {self._project_number};"
        
        data =  self.pull(table, fetchall=True)
        #1 / 0
        return data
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
        #return ZoneCurrentReport(component_number=self._component_number,
        #                             url=self._url,
        #                             installed=installed)
        #print('-->')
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
# -----------------------------------
#
class ZoneBasic(SQLdb):
    __slots__ = ['_url',  '_component_number',
                 '_zone_number', '_zone',
                 '_weight', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._zone_number = assembly_number
    #
    # -----------------------------------
    #
    def _get_zone(self):
        """ """
        # [number, name, facility, item description]
        #row = self._pull_item('item_number')
        #item_number = row[0][0] #[3]
        # row = list(map(list, zip(*row)))
        # self.zone = self._item_pull(item_number=row[3])
        self._zone = ItemBasic(number=self._zone_number,
                               url=self._url)
    #
    def isin_zone(self, coordinates: list) -> bool:
        """"""
        # corners = np.array(self.item.box_coordinates())
        coord = [item.value for item in coordinates]
        coord = np.array([coord])
        # return bounding_box(coordinates, corners)
        #zone = self.zone.bounding_box(coord)
        equipment = self._zone.equipment
        zone = equipment.is_zone(coord)
        return zone[0]

    #
    # -----------------------------------
    #
    # def __setitem__(self, name: int|str,
    #                 values: tuple|list|dict|int|str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise(f"Item {name} already exist")
    #    except ValueError:
    #        1/0
    ##
    # def __getitem__(self, name: int|str):
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        number = self._items[idx]
    #        #return ZoneItem(weight_number=number,
    #        #                url=self._url)
    #        # [number, weight, item, ]
    #        item = self._pull_item(weight_number=number)
    #        return self._item_pull(item_number=item[2])
    #    except ValueError:
    #        raise IndexError(f' Zone {name} not valid')
    #
    def report(self):
        """ """
        return ZoneCurrentItemReport(assembly_number=self._zone_number,
                                     component_number=self._component_number,
                                     url=self._url)
    #
    # -----------------------------------
    #
    @property
    def area(self):
        """ """
        1/0
        return self._area
    #
    #
    # -----------------------------------
    #
    #
    @property
    def name(self):
        """ """
        row = self._pull_item()[0]
        return row[1]

    #
    @property
    def coordinates(self):
        """ """
        return self._item.coordinates

    #
    # ---------------------------------
    #
    def _get_df(self):
        """ """
        table = f"SELECT AssetAssembly.*,\
                         Organization.name, Asset.name, AssetComponent.name, \
                         Item.name, OrganizationStaff.name\
                    FROM AssetAssembly\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Item on Item.number = AssetAssembly.item_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN AssetOrganization ON Asset.number = AssetOrganization.asset_number\
                    INNER JOIN Organization ON Organization.number = AssetOrganization.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                    AND AssetAssembly.number = {self._zone_number} ;"
        data = self.pull(table, fetchall=True)
        #
        cols = ['number', 'name',
                'component_number', 'item_number', 'originator_number',
                'document_number', 'timestamp', 'remarks',
                'organization', 'asset', 'component',
                'item', 'originator', ]
        dfnew = self.db.DataFrame(data, columns=cols)
        #
        cols = ['number', 'name', 'organization', 'asset', 'component',
                'item', 'originator', 'timestamp', 'remarks']
        return dfnew.select(cols)

    #
    # ---------------------------------
    #
    def get_plot(self):
        """ """
        return self._zone.get_mesh()

    #
    def plot_vista(self, legend: bool = True,
                   view: bool = True,
                   items: bool = True):
        """ """
        import pyvista as pv
        #
        #pv.global_theme.color_cycler = 'default'
        pl = pv.Plotter()
        #
        data = self._pull_item()[0]
        name = data[1]
        pl.add_mesh(self._item.get_mesh(),
                    label=name,
                    opacity=0.5)
        # plot assembly's items
        if items:
            # for key, item in self._item.items():
            for key, item in self._item.items():
                pl.add_mesh(item.get_mesh(),
                            # color='green',
                            # label=key,
                            opacity=0.5)
        #
        if legend:
            pl.add_legend()
        #
        if view:
            pl.show_axes()
            pl.show()
        else:
            return pl

    #
    #
    def get_shape(self, server):
        """ """
        return self._item.get_shape(server)

    #
    def plot(self, legend: bool = True,
             view: bool = True,
             items: bool = True):
        """ """
        1/0
        from nicegui import events, ui
        #
        with ui.element():
            #context_menu = ui.context_menu()
            with ui.scene(width=285, height=220,
                          #on_click=handle_click,
                          #click_events=['contextmenu']
                          ) as scene:
                #box = self.zone.get_scene(scene)
                equipment = self._item.equipment
                shape = equipment.shape.geometry
                coord = equipment.coordinates.Global
                box = scene.box(width=shape._width,
                                height=shape._height,
                                depth=shape._length,
                                wireframe=False)
                # position
                box.move(*coord[:3])
        #
        ui.run()
        #
        #import viser as viser
        #server = viser.ViserServer()
        #server = self.zone.get_shape(server)
        ## plot assembly's items
        #if items:
        #    for key, item in self._item.items():
        #        server = item.get_shape(server)
        #
        #if view:
        #    print("Server running")
        #    while True:
        #        time.sleep(10.0)
        #    #
        print("running server")
    #
    # -----------------------------------
    #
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
                 'where': deque([f'AssetAssembly.number = {self._zone_number}' ]),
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
#
# -----------------------------------
#
class AssemblyOrgBasic(AssemblyBasic):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        #self._zonex = ItemXXBasic(component_number, url=url)
    #
    # ---------------------------------
    #
    #def _pull_local(self, item:str = '*')-> list|tuple:
    #    """ """
    #    table = f"SELECT {item} FROM Assembly\
    #                WHERE component_number = '{self._component_number}';"
    #    return self.pull(table, fetchall=True)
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
            #return ZoneComponentBasic(assembly_number=number,
            #                          component_number=self._component_number,
            #                          url=self._url)
            #return ItemZoneGlobal(assembly_number=number,
            #                      component_number=self._component_number,
            #                      url=self._url)
            #self._item_push = ZoneItemPush(number=number,
            #                               url=self._url)
            #self._push_zone(name, values)
            return ItemAssemblyBasic(assembly_number=number,
                                     component_number=self._component_number,
                                     url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid') 
    #
    #
    # ---------------------------------
    #
    #
    # ---------------------------------
    #
#
#
class AssemblyOrgGlobal(AssemblyOrgBasic):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._push_zone = ZonePush(component_number,
                                   url=self._url)
        #self._zone = AssemblyOrgGlobal(component_number,
        #                               url=url)

    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneComponentGlobal(assembly_number=number,
                                       component_number=self._component_number,
                                       url=self._url)
            #return self._zone[name]
        except ValueError:
            raise IndexError(f' Zone {name} not valid')
    #
    #def __setitem__(self, name: int|str,
    #                 values: tuple|list|dict|int|str) -> None:
    #    """
    #    """
    #    try:
    #        idx = self._labels.index(name)
    #        raise f"Item {name} already exist"
    #    except ValueError:
    #        self._push_zone(name, values)
    #
    # ---------------------------------
    #
#
#
class ItemAssemblyBasic(PushGeneralBasic):
    __slots__ = ['_url', '_db_name', '_component_number',
                 '_assembly_number']

    def __init__(self, component_number: int,
                 assembly_number:int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._assembly_number = assembly_number
        self._item = ComponentItem(component_number,
                                   url=self._url)
    #
    # -----------------------------------
    #
    #def _pull_local(self, item: str = '*',
    #                fetchall:bool=True) -> list | tuple:
    #    """
    #    """
    #    table = f"SELECT Item.{item} \
    #              FROM Item \
    #              INNER JOIN ItemStatus on Item.number = ItemStatus.item_number\
    #            WHERE Item.assembly_number = {self._assembly_number}\
    #            AND Item.component_number = {self._component_number}\
    #            AND ItemStatus.installed = 1;"
    #    #
    #    rows = self.pull(table, fetchall)
    #    return rows
    #
    def _pull_local(self, item: str = '*', fetchall:bool=True) -> list | tuple:
        """ """
        table = f"SELECT {item} \
                    FROM AssetAssembly \
                    WHERE component_number = '{self._component_number}'\
                    AND number = '{self._assembly_number}';"
        data = self.pull(table, fetchall=fetchall)
        return data
    #
    @property
    def zone(self):
        """ """
        name = self._pull_local('name', fetchall=False)[0]
        return self._item[name]
    #
    @zone.setter
    def zone(self, values: dict) -> int:
        """ """
        #1 / 0
        name = self._pull_local('name', fetchall=False)[0]
        self._item[name] = values
        item = self._item[name]
        #
        #1/0
        #newval = self.update(name, values)
        #date = datetime.datetime.now().isoformat()
        #newval.update({'assembly_number': self._assembly_number,
        #               'item_number':item.number,
        #               'timestamp': date})
        #
        #newval.pop('name')
        #cols = list(newval.keys())
        #col_values = list(newval.values())
        #number = self._push_data(table='AssemblyItem',
        #                         cols=cols, values=col_values)
        return item.number
#
#
class ZonePush(PushGeneral):
    __slots__ = ['_url', '_db_name',
                 '_component_number', '_item']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._item = ComponentItem(component_number,
                                   url=self._url)
    #
    # -----------------------------------
    #
    def __call__(self, name: str, values: dict) -> int:
        """ """
        self._item[name] = values
        item = self._item[name]
        #
        #newval = self.update(name, values)
        #date = datetime.datetime.now().isoformat()
        #newval.update({'component_number': self._component_number,
        #               'timestamp': date,
        #               'item_number': item.number,})
        #
        #cols = list(newval.keys())
        #col_values = list(newval.values())
        #number = self._push_data(table='AssetAssembly',
        #                         cols=cols, values=col_values)
        #return number
#
#
# -----------------------------------
#
class ZoneComponentGlobal(ZoneBasic):
    __slots__ = ['_url', '_component_number',
                 '_zone_number', '_zone',
                 '_item', '_equipment']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 url: str):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        #self.item = ItemZoneGlobal(assembly_number=assembly_number,
        #                           component_number=component_number,
        #                           url=self._url)
        #
        #self.equipment = EquipmentZoneGlobal(assembly_number=assembly_number,
        #                                     component_number=component_number,
        #                                     url=self._url)
        #
        #self._get_zone()
        #self._zone = AssemblyOrgGlobal(component_number,
        #                              url=url)
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = f"SELECT {item} FROM AssemblyItem \
                WHERE assembly_number = {self._zone_number} ;"
        #
        rows = self.pull(table, fetchall=True) #
        #rows = sorted(rows, key=itemgetter(0))
        return rows
    #
    # -----------------------------------
    #
    #def zone(self):
    #    """ """
    #    1/0
    #
    # -----------------------------------
    #
#
#
class ZoneComponentProject(ZoneBasic):
    __slots__ = ['_url', '_component_number',
                 '_project_number', '_asset_number',
                 '_zone_number', '_zone',
                 '_item', '_equipment']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 asset_number:int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        self._project_number = project_number
        self._asset_number = asset_number
        #
        self._item = ItemZoneProject2(assembly_number=assembly_number,
                                     component_number=component_number,
                                     asset_number=asset_number,
                                     project_number=project_number, 
                                     url=self._url)
        #
        self._equipment = EquipmentZoneGlobal(assembly_number=assembly_number,
                                              component_number=component_number,
                                              #project_number=project_number,
                                              url=self._url)
        #
        self._get_zone()
    #
    # -----------------------------------
    #
    def equipment(self, items: list|tuple|dict|None = None):
        """ """
        return self._equipment
    #
    def item(self, items: list|tuple|dict|None = None):
        """ """
        return self._item
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = f"SELECT Item.{item} \
                    FROM Item \
                    INNER JOIN AssetAssembly ON AssetAssembly.number = Item.assembly_number \
                    INNER JOIN AssetComponent ON Item.component_number = AssetComponent.number \
                    INNER JOIN WeightGroup ON WeightGroup.asset_number = AssetComponent.asset_number \
                WHERE AssetAssembly.number = {self._zone_number}\
                AND AssetComponent.number = {self._component_number}\
                AND AssetComponent.asset_number = {self._asset_number}\
                AND WeightGroup.project_number = {self._project_number}\
                ;"
        #       
        #
        rows = self.pull(table, fetchall=True) #
        #rows = sorted(rows, key=itemgetter(0))
        return rows
    #
    # -----------------------------------
    #
    def _equipment_group(self):
        """ """
        # TODO: CoG in global system?
        #groups2 = groupby(group1, lambda x: x[0])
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
    # -----------------------------------  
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
    def report(self, installed: bool = False):
        """ """
        return ZoneProjectItemReport(assembly_number=self._zone_number,
                                     component_number=self._component_number,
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
                                  'AssetAssembly.name', 'Item.name',
                                  'Project.description', 'Project.timestamp',
                                  'WeightGroupBreakdown.group_predecessor']),
                 'case': deque([]),
                 'from': deque(['Project']),
                 'inner': deque([('OrganizationStaff', 'OrganizationStaff.number = Project.owner_number'),
                                 ('WeightGroup', 'WeightGroup.project_number = Project.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('WeightGroupItem', 'WeightGroupItem.group_number = WeightGroup.number'),
                                 ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('ProjectPhase', 'ProjectPhase.project_number = Project.number'),
                                 ('Item', 'WeightGroupItem.item_number = Item.number'),
                                 ('AssetComponent', 'AssetComponent.number = Item.component_number'),
                                 ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number')]),
                 'where': deque(['WeightGroupPhase.phase_number = ProjectPhase.number']),
                 'and_where': deque([f"Project.number = {self._project_number}",
                                    # f"AssetAssembly.number = {self._zone_number}",
                                     f"Asset.number = {self._asset_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        #
        table = {'select': deque(['Project.name', 'OrganizationStaff.name',
                                   'WeightGroup.name', 'WeightGroup.number',
                                   'WeightGroupBreakdown.level',
                                   'ProjectPhase.name',
                                   'Asset.name', 'AssetComponent.name',
                                   'AssetAssembly.name','AssetAssembly.number',
                                  'Item.name',
                                   'Project.description', 'Project.timestamp',
                                   'WeightGroupBreakdown.group_predecessor']),
                 'case': deque([]),
                 'from': deque(['Project']),
                 'inner': deque([('OrganizationStaff', 'OrganizationStaff.number = Project.owner_number'),
                                 ('WeightGroup', 'WeightGroup.project_number = Project.number'),
                                 ('Asset', 'Asset.number = WeightGroup.asset_number'),
                                 ('WeightGroupBreakdown', 'WeightGroupBreakdown.group_number = WeightGroup.number'),
                                 ('WeightGroupItem', 'WeightGroupItem.group_number = WeightGroup.number'),
                                 ('Item', 'WeightGroupItem.item_number = Item.number'),
                                 ('AssetComponent', 'AssetComponent.number = WeightGroupBreakdown.component_number'),
                                 ('WeightGroupPhase', 'WeightGroupPhase.group_number = WeightGroup.number'),
                                 ('ProjectPhase', 'ProjectPhase.project_number = Project.number'),
                                 ('AssetAssembly', 'AssetAssembly.number = Item.assembly_number')]),
                 'where': deque(['WeightGroupPhase.phase_number = ProjectPhase.number']),
                 'and_where': deque([f"Project.number = {self._project_number}",
                                     f"Asset.number = {self._asset_number}",
                                     f"AssetComponent.number = {self._component_number}"]),
                 'group_by': deque([]),
                 'order': deque([]),
                 }
        #
        table2 = self.builder.table(table)
        data = self.pull(table2, fetchall=True)
        #
        data = [[*item[:-1], 0] if item[-1] is None else list(item)
                for item in data]

        data = sorted(data, key=itemgetter(-1))
        data3 = [item for item in data
                 if item[9] == self._zone_number]
        #
        #
        data4 = []
        for item3 in data3:
            flag = item3[3]
            for item in data:
                if item[-1] == flag:
                    data4.append(item)
                    flag = item[3]
        # update data
        data3.extend(data4)
        #
        flag = self._zone_number
        data2 = []
        for item in reversed(data):
            if item[3] == flag:
                data2.append(item)
                flag = item[-1]
        #
        data2.extend(data3)
        data = sorted(data2, key=itemgetter(-1))
        #
        groups = self._groups()
        data = [[*item[:-1], groups[item[-1]]] if item[-1]
                else [*item[:-1], '--']
                for item in data]
        #
        #
        #groups = self._groups()
        #data = [[*item[:-1], groups[item[-1]]] if item[-1]
        #        else [*item[:-1], '--']
        #        for item in data]
        #
        data = list(map(list, zip(*data)))
        cols = ['project', 'owner', 'group', 'group_number',
                'level', 'phase',
                'asset', 'component',
                'assembly', 'assembly_number',
                'item',
                'description', 'date',
                'group_predecessor']
        data = {item: data[x] for x, item in enumerate(cols)}
        #
        df = self.db.DataFrame(data, columns=cols)
        #
        test = Tree()
        return test.item(df, self._url)

#
# -----------------------------------
#
class AssemblyGroupBasic(AssemblyBasic):
    __slots__ = ['_url', '_component_number',
                 '_push_zone', '_group_number']

    def __init__(self, component_number: int,
                 group_number:int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._group_number = group_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT AssetAssembly.{item}\
                    FROM AssetAssembly\
                    INNER JOIN WeightGroup ON AssetAssembly.component_number = WeightGroup.component_number\
                    AND AssetAssembly.component_number = {self._component_number} \
                    AND WeightGroup.number = {self._group_number};"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneGroupBasic(assembly_number=number,
                                  component_number=self._component_number,
                                  group_number= self._group_number,
                                  url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid')
    #
    # ---------------------------------
    #
#
class ZoneGroupBasic(ZoneBasic):
    __slots__ = ['_url', '_component_number',
                 '_group_number', '_zone_number',
                 'zone', '_weight', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 group_number: int,
                 url: str):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        self._group_number = group_number
        self._item = ItemZoneProject(assembly_number=assembly_number,
                                     component_number=component_number,
                                     group_number= self._group_number,
                                     url=self._url)
        #
        self._get_zone()
    #
    #
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        #table = f"SELECT {item} FROM AssetAssembly \
        #        WHERE number = {self._zone_number} ;"

        table = (f"SELECT AssetAssembly.{item} \
                    FROM AssetAssembly\
                    INNER JOIN WeightGroup ON AssetAssembly.component_number = WeightGroup.component_number\
                    AND AssetAssembly.component_number = {self._component_number} \
                    AND AssetAssembly.number = {self._zone_number} \
                    AND WeightGroup.number = {self._group_number};")
        rows = self.pull(table, fetchall=True) #
        #rows = sorted(rows, key=itemgetter(0))
        return rows
    #
    #
#
# -----------------------------------
#
class AssemblyGroupGlobal(AssemblyBasic):
    __slots__ = ['_url', '_component_number',
                 '_push_zone', '_group_number']

    def __init__(self, component_number: int,
                 group_number:int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._group_number = group_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item:str = '*')-> list|tuple:
        """ """
        table = f"SELECT AssetAssembly.{item}\
                    FROM AssetAssembly\
                    INNER JOIN WeightGroupBreakdown ON AssetAssembly.component_number = WeightGroupBreakdown.component_number \
                    INNER JOIN WeightGroup ON WeightGroup.number = WeightGroupBreakdown.group_number \
                    AND AssetAssembly.component_number = {self._component_number} \
                    AND WeightGroup.number = {self._group_number};"
        rows = self.pull(table, fetchall=True)
        return rows
    #
    # ---------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return ZoneGroupGlobal(assembly_number=number,
                                   component_number=self._component_number,
                                   group_number= self._group_number,
                                   url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid')
    #
    # ---------------------------------
    #
#
#
class ZoneGroupGlobal(ZoneBasic):
    __slots__ = ['_url', '_component_number',
                 '_group_number', '_zone_number',
                 'zone', 'equipment', '_item']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 group_number: int,
                 url: str):
        """
        """
        super().__init__(component_number=component_number,
                         assembly_number=assembly_number,
                         url=url)
        #
        self._group_number = group_number
        self._item = ItemZoneProjectGlobal(assembly_number=assembly_number,
                                           component_number=component_number,
                                           group_number= self._group_number,
                                           url=self._url)
        #
        self._get_zone()
        #
        self.equipment = EquipmentZoneGlobal(assembly_number=assembly_number,
                                             component_number=component_number,
                                             url=self._url)
    #
    #
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """
        [number, name, facility, item description]
        """
        table = (f"SELECT AssetAssembly.{item} \
                    FROM AssetAssembly\
                    INNER JOIN WeightGroupBreakdown ON AssetAssembly.component_number = WeightGroupBreakdown.component_number \
                    INNER JOIN WeightGroup ON WeightGroup.number = WeightGroupBreakdown.group_number \
                    AND AssetAssembly.component_number = {self._component_number} \
                    AND AssetAssembly.number = {self._zone_number} \
                    AND WeightGroup.number = {self._group_number};")
        rows = self.pull(table, fetchall=True) #
        #rows = sorted(rows, key=itemgetter(0))
        return rows
    #
#
#
#
#
#
# -----------------------------------
#
class AssemblyOrgBasicX(AssemblyBasic):
    __slots__ = ['_url', '_component_number', '_push_zone']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
        # self._zonex = ItemXXBasic(component_number, url=url)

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
            # return ItemZoneGlobal(assembly_number=number,
            #                      component_number=self._component_number,
            #                      url=self._url)
            # self._item_push = ZoneItemPush(number=number,
            #                               url=self._url)
            # self._push_zone(name, values)
            # return ItemAssemblyBasic(assembly_number=number,
            #                         component_number=self._component_number,
            #                         url=self._url)
        except ValueError:
            raise IndexError(f' Zone {name} not valid')
            #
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
        # self._get_zone()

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
    @property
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