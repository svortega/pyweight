# Copyright (c) 2020 pyweight
#
# Python stdlib imports
#from collections.abc import Mapping
#from dataclasses import dataclass
#import datetime
#from operator import itemgetter
#from operator import sub
import time


# package imports
#from pyweight.utils.sqlwrap.main import GeneralSQL, SQLdb
#from pyweight.database.db_read import WCDB_read
#from pyweight.database.db_new import WCDB_new
#from pyweight.process.item.equipment import EquipmentItem
#from pyweight.database.comms import Coordinates, Mass
from pyweight.wcm.postprocess.item import ItemCurrentUnitReport
from pyweight.wcm.process.item.utils import ItemToolBasic
#from pyweight.process.project.phase import Phase


#
#
#
# ----------------------------------
#
#@dataclass
class ItemBasic(ItemToolBasic):
    __slots__ = ['_url', 'number', 'name']
    
    def __init__(self, number:int, url: str):
        """
        """
        super().__init__(url=url)
        self.number = number
        self.get_data()
    #
    # -----------------------------------
    #
    def _pull_item(self):
        """ """
        table = (f"SELECT * FROM Item \
                  WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        rows = self.pull(table)
        return rows
    #
    #
    #def pull_coordinate_item(self, number:int|None=None):
    #    """
    #    """
    #    #
    #    item = self._pull_data(query='ItemEquipment',
    #                           item='item_number',
    #                           number=number,
    #                           timestamp=False)
    #    #
    #    rows = self._pull_data(query='EquipmentPosition',
    #                           item='equipment_number',
    #                           number=item[2],
    #                           timestamp=False)
    #    #
    #    if number:
    #        return self._coord_system(number=rows[2],
    #                                  transformation = rows[3],
    #                                  datum=rows[-1])
    #    else:
    #        output = []
    #        for row in rows:
    #            output.append(self._coord_system(number=row[2],
    #                                             transformation = row[3],
    #                                             datum=row[-1]))
    #        return output
    ##
    ##
    #def pull_mass_item(self, number:int):
    #    """"""
    #    rows = self._pull_data(query='ItemMass',
    #                           item='item_number',
    #                           number=number,
    #                           fetchall = True,
    #                           timestamp=False)
    #    #
    #    weight = {}
    #    for row in rows:
    #        mass = self._pull_data(query='Mass',
    #                               number=row[3],
    #                               timestamp=False)
    #        coord = self._pull_data(query='CoG',
    #                                number=mass[-1],
    #                                timestamp=False)
    #        CoG = Coordinates(*coord, row[-1])
    #        # TODO: mass_type should be a tuple
    #        #user = self._pull_data(query='Resource', number=row[8], timestamp=False)
    #        #status = self._pull_data(query='Status', number=row[4], timestamp=False)
    #        weight[row[2]] = Mass(number=row[0],
    #                              mass_type=row[2],
    #                              unit=mass[1],
    #                              quantity=mass[2],
    #                              net=mass[3],
    #                              net_allowance=mass[4],
    #                              #weight=mass[1],
    #                              CoG=CoG,
    #                              timestamp=row[5],
    #                              )
    #    #
    #    #weight = dict_to_namedtuple(weight)
    #    return weight
    #
    #
    def get_data(self):
        """ """
        #table = (f"SELECT * FROM Item \
        #          WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        #rows = self.pull(table)
        rows = self._pull_item()
        #
        #number = rows[0]
        self.name = rows[1]
        #component = rows[2]
        #zone = rows[3]
        #doc = rows[7]
        #
        #self._dimension = self.pull_dimension_item(number=number)
        #self._mass = self.pull_mass_item(number=number)
        #self._footprint = self.pull_footprint_item(number=number)
        #self._coordinates = self.pull_coordinate_item(number=number)
        #
        #self._component = self.pull_component(number=component)
        #self._zone = self.pull_assembly(number=zone)
        #
        #self._documents = self.pull_document(number=doc)
        #
        #print('---')
    #
    # -----------------------------------
    #
    @property
    def asset(self):
        """ """
        return self.component.asset
    #
    @property
    def component(self):
        """"""
        #table = (f"SELECT * FROM Item \
        #          WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        #rows = self.pull(table)
        rows = self._pull_item()
        component = rows[2]
        return self._component(number=component)
    #
    @property
    def assembly(self):
        """ """
        #table = (f"SELECT * FROM Item \
        #          WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        #rows = self.pull(table)
        rows = self._pull_item()
        zone = rows[3]
        return self._assembly(number=zone)
    
    @property
    def zone(self):
        """ """
        return self.assembly
    #
    # -----------------------------------
    #
    @property
    def installed(self)->bool:
        """ """
        table = (f"SELECT * FROM ItemStatus \
                  WHERE item_number = {self.number};")
        rows = self.pull(table)
        flag = rows[4]
        #project_number = rows[5]
        if flag:
            return True
        return False

    @installed.setter
    def installed(self, project):
        """ """
        #
        #phase = project.phase
        #
        table = (f"SELECT * FROM ItemStatus \
                  WHERE item_number = {self.number};")
        rows = self.pull(table)
        try:
            flag = rows[4]
            #project_number = rows[5]
            #if flag == 1:
            table = f'UPDATE ItemStatus SET project_number = {project.number}\
                          WHERE item_number = {self.number};'
            self.push(table)
            if flag != 1:
                phase = project.phase
                if phase.installed_flag == 1:
                    table = f'UPDATE ItemStatus SET installed = {phase.installed_flag}\
                              WHERE item_number = {self.number};'
                    self.push(table)
                    #
                    #table = f'UPDATE ItemStatus SET project_number = {project.number}\
                    #          WHERE item_number = {self.number};'
                    #self.push(table)
        except TypeError:
            phase = project.phase
            if phase.installed_flag == 1:
                table = f'UPDATE ItemStatus SET installed = {phase.installed_flag}\
                          WHERE item_number = {self.number};'
                self.push(table)
                #
                table = f'UPDATE ItemStatus SET project_number = {project.number}\
                          WHERE item_number = {self.number};'
                self.push(table)
        #
        #
        #if flag:
        #    if flag == 1:
        #        table = f'UPDATE ItemStatus SET project_number = {project.number}\
        #                  WHERE item_number = {self.number};'
        #        self.push(table)
        #    else:
        #        1 / 0
        #else:
        #    if flag == 0:
        #        1 / 0
        #    else:
        #        if phase.installed_flag == 1:
        #            table = f'UPDATE ItemStatus SET installed = {phase.installed_flag}\
        #                      WHERE item_number = {self.number};'
        #            self.push(table)
        #            #
        #            table = f'UPDATE ItemStatus SET project_number = {project.number}\
        #                      WHERE item_number = {self.number};'
        #            self.push(table)
    #
    #@property
    #def operational(self):
    #    """ """
    #    table = (f"SELECT * FROM ItemStatus \
    #              WHERE item_number = {self.number};")
    #    rows = self.pull(table)
    #    flag = rows[3]
    #    if flag:
    #        return True
    #    return False

    #@operational.setter
    #def operational(self, mass):
    #    """ """
    #    table = (f"SELECT * FROM ItemStatus \
    #              WHERE item_number = {self.number};")
    #    rows = self.pull(table)
    #    flag = rows[3]
    #    project_number = rows[4]
    #    1/0
    #
    # -----------------------------------
    #
    #@property
    #def equipment(self):
    #    """ """
    #    table = (f"SELECT * FROM ItemEquipment \
    #              WHERE item_number = {self.number};")
    #    # [number, item_number, equipment_number, docs, time]
    #    data = self.pull(table)
    #    return  EquipmentItem(number=data[2], url=self._url)
    #    #return equipment
    ##
    #@property
    #def coordinates(self):
    #    """"""
    #    return self.pull_coordinate_item(self.number)
    ##
    #@property
    #def mass(self):
    #    """"""
    #    return self.pull_mass_item(self.number)
    ##
    #@property
    #def shape(self):
    #    """"""
    #    #return self.pull_shape_item(self.number)
    #    return self.equipment.shape
    #
    #
    @property
    def documents(self):
        """"""
        #table = (f"SELECT * FROM Item \
        #          WHERE number = {self.number};")
        # [number, name, discipline, docs, time, description]
        #rows = self.pull(table)
        rows = self._pull_item()
        doc = rows[7]
        return self._pull_document(number=doc)
    #
    #
    # -----------------------------------    
    #
    def report(self):
        """ """
        return ItemCurrentUnitReport(number=self.number,
                                     url=self._url)
    #
    # -----------------------------------    
    #    
    def get_mesh(self):
        """
        pyvista mesh in global coord
        """
        import pyvista  as pv
        #
        try:
            equipment = self.equipment
            coord = self.coordinates.Global
            mesh = equipment._geometry_mesh(coord)
            #
        except TypeError:
            # TODO : weak hack
            mass = self.mass
            coord = mass['dry'].CoG
            centre = coord[2:5]
            mesh = pv.Sphere(radius=0.50,
                             center=centre)
            #1 / 0
        #
        return mesh
    #
    def plot_vista(self, legend:bool=True, view:bool=True):
        """ """
        #pv.global_theme.color_cycler = 'default'
        import pyvista  as pv
        pl = pv.Plotter()
        pl.add_mesh(self.get_mesh(),
                    label=self.name,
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
    def get_shape(self, server,
                  name_flag: bool = True):
        """ """
        position = self.centre()
        size = self.shape
        #
        #name = None
        #if name_flag:
        name = self.name
        #
        if size.shape in ['box']:
            dimensions=(size.length, size.width, size.height)
            color=(100, 255, 100)
            item = server.scene.add_box(
                name=name,
                dimensions=dimensions,
                color=color,
                position=position,
                )
        elif size.shape in ['sphere']:
            radius = size.diameter * 0.50
            color=(255, 0, 0) # Red
            item = server.scene.add_icosphere(
                name=name,
                radius=radius,
                color=color,  
                position=position,
            )
        #
        return server
    #
    def plot(self, legend:bool=True, view:bool=True):
        """ """
        import viser as viser
        server = viser.ViserServer()
        # Add 3D objects to the scene
        server = self.get_shape(server)
        #
        if view:
            print("Server running")
            while True:
                time.sleep(10.0)
        else:
            return server
    #
    #
    def get_scene(self, scene):
        """ """
        1/0
        equipment = self.equipment
        shape = equipment.shape.geometry
        coord = equipment.coordinates.Global
        box = scene.box(width=shape._width,
                        height=shape._height,
                        depth=shape._length,
                        wireframe=False)
        # position
        box.move(*coord[:3])
        # rotation in radians
        #box.rotate()
        # Scaling
        #box.scale(sx=2, sy=1, sz=0.5)
        #
        return box
    #
    # -----------------------------------
    #
    def __str__(self) -> str:
        """ """      
        df = self.df
        table = self.db.tabulate(df)
        return table      
    #
    # -----------------------------------
    #
    @property
    def df(self):
        """ """
        df = self._get_df()
        return df.to_native()
    #
    def _get_df(self):
        """ """
        data = self.pull_item(number=self.number)
        #
        zone =  self.assembly
        data_df = []
        for key, item in data.mass.items():
            data_df.append([data.number, data.name,
                            zone.asset, zone.component, zone.name,
                            #self.component.name, self.assembly.name, 
                            item.mass_type, item.unit, item.quantity,
                            item.net, item.net_allowance, item.gross, *item.CoG[1:5],
                            data.equipment.shape.type,  #*data.coordinate[1:5],
                            data.equipment.shape.footprint.name])
        #
        cols = ['number', 'name',
                'asset', 'component', 'assembly',
                'mass_type', 'unit', 'quantity', 'net', 'net_allowance', 'gross', 
                'cog_x',  'cog_y', 'cog_z',  'cog_system',
                'shape',
                #'coord_x', 'coord_y', 'coord_z', 'coord_system',
                'footprint', ]
                #'originator', 'timestamp']
        return  self.db.DataFrame(data_df, columns=cols)
#


    