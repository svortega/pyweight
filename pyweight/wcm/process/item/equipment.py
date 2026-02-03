# Copyright (c) 2020 pyweight
#
# Python stdlib imports
#from collections.abc import Mapping
import datetime
import time

# package imports
from pyweight.database.process.db_query import ReadQuery
from pyweight.database.utils.db_utils import MapGeneralSQL, PushGeneral
from pyweight.utils.textio.main import find_keyword
#from pyweight.database.process.db_read import WCDB_read


from pyweight.wcm.process.item.geometry import (Box, Cylinder,
                                                Sphere, ShapeItem)
#
#

class EquipmentItem(ReadQuery):
    __slots__ = ['_equipment_number']
    
    def __init__(self, number:int, url: str):
        """
        number: equipment number
        """
        super().__init__(url=url)
        self._equipment_number = number
        #self.get_data()
    #
    # -----------------------------------
    #
    def _pull_item(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM Equipment \
                  WHERE number = {self._equipment_number};"
        # [number, name, component, assembly]
        rows = self.pull(table)
        return rows
    #
    # -----------------------------------
    #
    def _shape(self, equipment_number:int|None=None):
        """"""
        #
        table = f"SELECT Shape.*,\
                  EquipmentShape.trans_number,\
                  EquipmentFootprint.footprint_number\
                FROM Equipment \
                INNER JOIN EquipmentShape ON Equipment.number = EquipmentShape.equipment_number\
                INNER JOIN Shape ON Shape.number = EquipmentShape.shape_number\
                INNER JOIN EquipmentFootprint ON Equipment.number = EquipmentFootprint.equipment_number\
                WHERE Equipment.number = {equipment_number};"
        shape = self.pull(table, fetchall=False)
        #
        if rotation := shape[-2]:
            rotation = self._transformation(number=rotation)
        #
        if foot := shape[-1]:
            foot = self._footprint(number=foot)
        #
        #1/0
        if shape[1] == 'box':
            geom = Box(length=shape[2], width=shape[3],
                       height=shape[4], origin=shape[6])
        elif shape[1] == 'cylinder':
            geom = Cylinder(diameter=shape[5], height=shape[4],
                            origin=shape[6])
        elif shape[1] == 'sphere':
            geom = Sphere(diameter=shape[5],
                          origin=shape[6])
        else:
            raise ValueError(f"Unknown shape: {shape[1]}")
        #
        return ShapeItem(number=shape[0],
                         type=shape[1],
                         geometry=geom,
                         #origin=shape[6],
                         transformation=rotation,
                         footprint=foot)
    #
    # -----------------------------------
    #
    @property
    def number(self):
        """ """
        return self._equipment_number
    #
    @property
    def name(self):
        """ """
        name = self._pull_item(item='name')
        return name[0]
    #
    @property
    def component(self):
        """"""
        rows = self._pull_item()
        component = rows[2]
        return self._component(number=component)
    #
    @property
    def coordinates(self):
        """"""
        row = self._pull_data(query='EquipmentPosition',
                              item='equipment_number',
                              number=self._equipment_number,
                              timestamp=False)
        
        return self._coord_system(number=row[2],
                                  transformation=row[-2],
                                  datum=row[-1])
        #return coord
    #
    @property
    def shape(self):
        """"""
        return self._shape(self._equipment_number)
    #
    @property
    def footprint(self):
        """"""
        #return self._footprint_item(self.number)
        rows = self._pull_data(query='EquipmentFootprint',
                               item='item_number',
                               number=self._equipment_number,
                               timestamp=False)
        return self._footprint(number=rows[2])
    #
    #
    # -----------------------------------    
    #
    def is_zone(self, points: list | tuple):
        """
        Coordinates : global system
        """
        shape = self.shape
        geom = shape.geometry
        rot = shape.transformation.rotation
        coord = self.coordinates.Global
        centre = coord[2:5]
        flag = geom.is_zone(coord=centre,
                            points=points,
                            rotation=rot)
        return flag
    #
    # -----------------------------------
    #
    #
    # -----------------------------------    
    #    
    def _geometry_mesh(self, coord: list):
        """
        Geometry's pyvista mesh
        coord : global system
        """
        shape = self.shape
        rot = shape.transformation.rotation
        mesh = shape.geometry._vista(coord,
                                     rotation=rot)
        #
        return mesh
    #
    def plot_vista(self, legend:bool=True,
                   view:bool=True):
        """ """
        #import pyvista  as pv
        #pv.global_theme.color_cycler = 'default'
        coord = self.coordinates.Global
        mesh_item = self._geometry_mesh(coord)
        #
        if view:
            import pyvista  as pv
            pl = pv.Plotter()
            if legend:
                pl.add_legend()            
            #
            pl.add_mesh(mesh_item,
                        label=self.name,
                        opacity=0.5)            
            #
            pl.show_axes()
            pl.show()
        else:
            return mesh_item
    #
    #
    #def get_shape(self, server,
    #              name_flag: bool = True):
    #    """ """
    #    position = self.centre()
    #    size = self.shape
    #    #
    #    #name = None
    #    #if name_flag:
    #    name = self.name
    #    #
    #    if size.shape in ['box']:
    #        dimensions=(size.length, size.width, size.height)
    #        color=(100, 255, 100)
    #        item = server.scene.add_box(
    #            name=name,
    #            dimensions=dimensions,
    #            color=color,
    #            position=position,
    #            )
    #    elif size.shape in ['sphere']:
    #        radius = size.diameter * 0.50
    #        color=(255, 0, 0) # Red
    #        item = server.scene.add_icosphere(
    #            name=name,
    #            radius=radius,
    #            color=color,
    #            position=position,
    #        )
    #    #
    #    return server
    #
    #def plot(self, legend:bool=True, view:bool=True):
    #    """ """
    #    import viser as viser
    #    server = viser.ViserServer()
    #    # Add 3D objects to the scene
    #    server = self.get_shape(server)
    #    #
    #    if view:
    #        print("Server running")
    #        while True:
    #            time.sleep(10.0)
    #    else:
    #        return server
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
        query2 = self._query_equipment()
        #query2['case'].extend([([('ItemStatus.installed = 1', 'Project.name')], 0, 'project_name')])
        #query2['inner'].extend([('ItemEquipment', 'ItemEquipment.equipment_number = Equipment.number')])
        query2['where'].extend([f'Equipment.number = {self._equipment_number}'])
        query2['and_where'].extend(['ItemStatus.installed = 1'])
        #query2['order'].extendleft(["AssetAssembly.number"])
        #
        table2 = self.builder.table(query2)
        rows = self.pull(table2, fetchall=True)
        #
        #
        #
        cols = [#'asset_number', 'asset_name',
                #'component_name', 'assembly_name',
                'equipment_number', 'equipment_name',
                #
                'shape_number', 'shape_name',
                'shape_length', 'shape_width', 'shape_height',
                'shape_diameter', 'shape_orientation',
                 #
                'item_name', 'mass_type',
                'unit', 'quantity', 'net', 'net_allowance',
                'weight_code_factor', 'gross',
                'cog_x', 'cog_y', 'cog_z',
                'project_name', 'project_factor']
        dfnew = self.db.DataFrame(rows, columns=cols)
        #
        #data = self._pull_item()
        #1 / 0
        #zone =  self.assembly
        #data_df = []
        #for key, item in data.mass.items():
        #    data_df.append([data._asset_number, data.name,
        #                    zone.asset, zone.component, zone.name,
        #                    #self.component.name, self.assembly.name,
        #                    item.mass_type, item.unit, item.quantity,
        #                    item.net, item.net_allowance, item.gross, *item.CoG[1:5],
        #                    data.shape.shape,  #*data.coordinate[1:5],
        #                    data.foorprint.name])
        #
        #cols = ['number', 'name',
        #        'asset', 'component', 'assembly',
        #        'mass_type', 'unit', 'quantity', 'net', 'net_allowance', 'gross',
        #        'cog_x',  'cog_y', 'cog_z',  'cog_system',
        #        'shape',
        #        #'coord_x', 'coord_y', 'coord_z', 'coord_system',
        #        'footprint', ]
        #        #'originator', 'timestamp']
        #return  self.db.DataFrame(data_df, columns=cols)
        return dfnew
#
#
# -----------------------------------
#
#
class EquipmentPush(PushGeneral):
    __slots__ = ['_url', 'equipment',
                 '_component_number']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
    #
    # -----------------------------------
    #
    def _push_item(self, name:str, values: dict):
        """ """
        newval = self.update(name, values)
        newval.update({'footprint_number': 1, })
        #
        for key, item in values.items():
            try:
                keyword = self.get_equipment_keyword(key)
            except OSError:
                continue
            #
            match keyword:
                case'name':
                    newval['name'] = item
                case 'coordinate':
                    (coord_number,
                     coord_system,
                     datum_number) = self.push_coordinate(item)
                    newval['coord_number'] = coord_number
                    newval['coord_trans_number'] = coord_system
                    newval['datum_number'] = datum_number
                case 'footprint':
                    number = self.push_footprint(item)
                    newval['footprint_number'] = number
                case 'shape':
                    number, trans_number = self.push_shape(item)
                    newval['shape_number'] = number
                    newval['shape_trans_number'] = trans_number
        #
        cols = ['name', 'component_number',
                'assembly_number']
        valequip = [newval['name'], self._component_number,
                    values['assembly_number']]
        equip_number = self._push_data(table='Equipment',
                                       cols=cols, values=valequip)
        #
        # Position
        try:
            coord_number = newval['coord_number']
            coord_number = self._push_data(table='EquipmentPosition',
                                           cols=['equipment_number',
                                                 'coord_number',
                                                 'trans_number',
                                                 'datum_number'
                                                 ],
                                           values=[equip_number,
                                                   coord_number,
                                                   newval['coord_trans_number'],
                                                   newval['datum_number'],
                                                   ])
        except KeyError:
            raise IOError('Position missing')
        # Items's size
        try:
            dim_number = newval['shape_number']
            dim_number = self._push_data(table='EquipmentShape',
                                         cols=['equipment_number',
                                               'shape_number',
                                               'trans_number',
                                               #'originator_number', 'timestamp'
                                               ],
                                         values=[equip_number,
                                                 dim_number,
                                                 newval['shape_trans_number'],
                                                 #newval['originator_number'], date
                                                 ])
        except KeyError:
            raise IOError('shape missing')
        # Items's footprint
        fprint_number = newval['footprint_number']
        base_number = self._push_data(table='EquipmentFootprint',
                                      cols=['equipment_number',
                                            'footprint_number',
                                            #'originator_number', 'timestamp'
                                            ],
                                      values=[equip_number,
                                              fprint_number,
                                              #newval['originator_number'], date
                                              ])
        #
        return equip_number
    #
    # ---------------------------------
    #
    def _push_equipmentX(self, name: str, values: dict,
                        assembly_number: int|None):
        """ """
        #date = datetime.datetime.now().isoformat()
        newval = {'name': name, 'footprint_number': 1,}
        #
        for key, item in values.items():
            try:
                keyword = self.get_equipment_keyword(key)
            except OSError:
                continue
            #
            match keyword:
                case'name':
                    newval['name'] = item
                case 'coordinate':
                    (coord_number,
                     coord_system,
                     datum_number) = self.push_coordinate(item)
                    newval['coord_number'] = coord_number
                    newval['coord_trans_number'] = coord_system
                    newval['datum_number'] = datum_number
                case 'footprint':
                    number = self.push_footprint(item)
                    newval['footprint_number'] = number
                case 'shape':
                    number, trans_number = self.push_shape(item)
                    newval['shape_number'] = number
                    newval['shape_trans_number'] = trans_number
        #
        cols = ['name', 'component_number',
                'assembly_number']
        valequip = [newval['name'], self._component_number,
                    assembly_number]
        equip_number = self._push_data(table='Equipment',
                                       cols=cols, values=valequip)
        #
        # Position
        try:
            coord_number = newval['coord_number']
            coord_number = self._push_data(table='EquipmentPosition',
                                           cols=['equipment_number',
                                                 'coord_number',
                                                 'trans_number',
                                                 'datum_number'
                                                 ],
                                           values=[equip_number,
                                                   coord_number,
                                                   newval['coord_trans_number'],
                                                   newval['datum_number'],
                                                   ])
        except KeyError:
            raise IOError('Position missing')
        # Items's size
        try:
            dim_number = newval['shape_number']
            dim_number = self._push_data(table='EquipmentShape',
                                         cols=['equipment_number',
                                               'shape_number',
                                               'trans_number',
                                               #'originator_number', 'timestamp'
                                               ],
                                         values=[equip_number,
                                                 dim_number,
                                                 newval['shape_trans_number'],
                                                 #newval['originator_number'], date
                                                 ])
        except KeyError:
            raise IOError('shape missing')
        # Items's footprint
        fprint_number = newval['footprint_number']
        base_number = self._push_data(table='EquipmentFootprint',
                                      cols=['equipment_number',
                                            'footprint_number',
                                            #'originator_number', 'timestamp'
                                            ],
                                      values=[equip_number,
                                              fprint_number,
                                              #newval['originator_number'], date
                                              ])
        #
        return equip_number
    #
    def push_equipment_coord(self, item_number:int,
                             date:str,
                             coordinates:list,
                             max_coordinates: list|None = None,
                             min_coordinates: list|None = None):
        """
        coordinates, description, date
        coordinates: [Northing (x), Easting (y), Elevation (z), system (global/local)]
        """
        # Push coordinates
        coord_number = self.push_coordinate(*coordinates)
        #
        # Max coordinates extension (floaters)
        max_coord_number = None
        if max_coordinates:
            max_coord_number = self.push_coordinate(*max_coordinates)
        #
        # Min coordinates extension (floaters)
        min_coord_number = None
        if min_coordinates:
            min_coord_number = self.push_coordinate(*min_coordinates)
        #
        #
        cols = ['item_number', 'coord_number', 'max_coord_number',
                'min_coord_number', 'timestamp']
        values = [item_number, coord_number, max_coord_number,
                  min_coord_number, date]
        lastrowid = self._push_data(table='ItemCoordinate', cols=cols, values=values)
        return lastrowid
    #
    def push_equipment_footprint(self, item_number:int,
                                 date:str,
                                 footprint:str):
        """ """
        table = f"SELECT number FROM Footprint WHERE name = '{footprint}';"
        foot_number = self.pull(table)[0]
        if not foot_number:
            raise IOError('footprint id: {footprint} not valid')
        #
        cols = ['item_number', 'footprint_number', 'timestamp']
        values = [item_number, foot_number, date]
        lastrowid = self._push_data(table='ItemFootprint',
                                    cols=cols, values=values)
        return lastrowid
    #
    def push_equipment_shape(self, item_number:int,
                             date:str|None,
                             length: float, width: float, height: float,
                             orientation: float = 0.0
                             ) -> int:
        """
        Adds a new item size to the database with the specified dimensions, orientation, and metadata.
        This function stores the item dimensions and other related details in the 'ItemDimension'
        table and returns the identifier of the newly created record.

        :param item_number: Unique identifier of the item.
        :param length: The length of the item.
        :param width: The width of the item.
        :param height: The height of the item.
        :param orientation: The orientation of the item in degrees. Defaults to 0.0.

        :return: The identifier of the newly created database record.
        :rtype: int
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        # push size
        dim_number = self.push_shape([length, width, height, orientation])
        #
        values = [item_number, dim_number, date]
        cols = ['item_number', 'dimension_number', 'timestamp']
        lastrowid = self._push_data(table='ItemDimension',
                                    cols=cols, values=values)
        return lastrowid
    #
    # -----------------------------------
    #
    def push_shape(self, values: list | tuple | dict)-> tuple[int,int]:
        """
        Adds dimensions of an object to the 'Dimension' table.

        This method pushes the provided dimensional data, including shape and
        orientation, into a specified table.
        """
        # push size
        trans_number = None
        newvals = {'name':None,
                   'length':None, 'width':None, 'height':None,
                   'diameter':None, 'origin' :"centroid"}
        #
        if isinstance(values, list|tuple):
            shape = self.get_shape_type(values[0])
            match shape:
                case 'box':
                    newvals['name'] = 'box'
                    newvals['length'] = values[1].value
                    newvals['width'] = values[2].value
                    newvals['height'] = values[3].value
                    trans_number = self.push_rotation(values[4])
                    newvals['origin'] = self.get_origin_keyword(values[5])
                case 'cylinder':
                    newvals['name'] = 'cylinder'
                    newvals['diameter'] = values[1].value
                    newvals['height'] = values[2].value
                    trans_number = self.push_rotation(values[3])
                    #try:
                    #    newvals['orientation'] = values[3].value
                    #except KeyError:
                    #    newvals['orientation'] = 0.0
                    newvals['origin'] = self.get_origin_keyword(values[4])
                case 'sphere':
                    newvals['name'] = 'sphere'
                    newvals['diameter'] = values[1].value
                    #try:
                    #    newvals['orientation'] = values[2].value
                    #except KeyError:
                    #    newvals['orientation'] = 0.0
                    trans_number = self.push_rotation(values[2])
                    newvals['origin'] = self.get_origin_keyword(values[3])
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = self.get_shape_keyword(key)
                match keyword:
                    case 'shape':
                        newvals['name'] = self.get_shape_type(item)
                    case 'length':
                        newvals['length'] = item.value
                    case 'width':
                        newvals['width'] = item.value
                    case 'height':
                        newvals['height'] = item.value
                    case 'diameter':
                        newvals['diameter'] = item.value
                    case 'rotation':
                        trans_number = self.push_rotation(item)
                    case 'translate':
                        raise NotImplementedError('translate')
                    case 'scale':
                        raise NotImplementedError('scale')
                    case 'transformation':
                        raise NotImplementedError('transformation')
                    case 'origin':
                        newvals['origin'] = self.get_origin_keyword(item)
            # Second run
            for key, item in values.items():
                keyword = self.get_shape_keyword(key)
                match keyword:
                    case 'size':
                        if isinstance(item, dict):
                            for idx, step in item.values():
                                new_key = self.get_dim_keyword(idx)
                                newvals[new_key] = step.value
                        elif isinstance(item, list | tuple):
                            if newvals['name'] == 'box':
                                temp = ['length', 'width', 'height']
                            elif newvals['name'] == 'cylinder':
                                temp = ['diameter', 'height']
                            else: # sphere
                                temp = ['diameter']
                            # get values
                            for idx, step in enumerate(temp):
                                newvals[step] = item[idx].value
        else:
            raise IOError(' input data not valid')
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        dim_number = self._push_data(table='Shape',
                                     cols=cols, values=newvals)
        return dim_number, trans_number
    #
    #
    def push_rotation(self, values: list|tuple|dict)->int:
        """
        """
        #
        newvals = {'sx': 0, 'sy': 0, 'sz': 0,
                   'rx': 0, 'ry': 0, 'rz': 0,
                   'tx': 0, 'ty': 0, 'tz': 0,}
        #
        if isinstance(values, list|tuple):
            axis = ['rx', 'ry', 'rz']
            idx = 0
            for item in values:
                #if isinstance(item, str):
                #    newvals['system'] = get_system_keyword(item)
                #    continue
                #
                newvals[axis[idx]] = item.value
                idx += 1
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = get_transform_keyword(item)
                match keyword:
                    #case 'system':
                    #    newvals['system'] = get_system_keyword(item)
                    case 'rx':
                        newvals['rx'] = item.value
                    case 'ry':
                        newvals['ry'] = item.value
                    case 'rz':
                        newvals['rz'] = item.value
        else:
            IOError('orientation input not valid')
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        lastrowid = self._push_data(table='Transformation',
                                    cols=cols, values=newvals)
        return lastrowid
    #
    def push_footprint(self, name:float, description:str)->int:
        """
        """
        #if not date:
        #    date = datetime.datetime.now().isoformat()
        values = [name, description]
        cols = ['name', 'description']
        lastrowid = self._push_data(table='Footprint',
                                    cols=cols, values=values)
        return lastrowid
    #    
    #
    # -----------------------------------
    #
    @staticmethod
    def get_equipment_keyword(word_in: str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               # "description": r"\b(description)\b",
               # "originator": r"\b(originator(s)?|user|staff)\b",
               # "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "coordinate": r"\b(coord(inate(s)?)?|location|position)\b",
               "footprint": r"\b(footprint|base)\b",
               "shape": r"\b(type|shape)\b"}
        match = find_keyword(word_in, key)
        return match
    #
    #
    @staticmethod
    def get_transform_keyword(word_in:str):
        """
        Transformation T = T.R.S
        """
        key = {"sx": r"\b(scale(_|-|\s*)?x|north(ing)?)\b",
               "sy": r"\b(scale(_|-|\s*)?y|east(ing)?)\b",
               "sz": r"\b(scale(_|-|\s*)?z|vertical|up)\b",
               "rx": r"\b(rotate(_|-|\s*)?x|north(ing)?)\b",
               "ry": r"\b(rotate(_|-|\s*)?y|east(ing)?)\b",
               "rz": r"\b(rotate(_|-|\s*)?z|vertical|up)\b",
               "tx": r"\b(translate(_|-|\s*)?x|north(ing)?)\b",
               "ty": r"\b(translate(_|-|\s*)?y|east(ing)?)\b",
               "tz": r"\b(translate(_|-|\s*)?z|vertical|up)\b",
               "system": r"\b(system)\b",
               }
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def get_shape_type(word_in:str):
        """
        """
        key = {"box": r"\b(box|cube|block|rectangle|cuboid)\b",
               "sphere": r"\b(sphere|ball|orb)\b",
               "cylinder": r"\b(cylinder|column|tub(ular|e))\b",}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def get_shape_keyword(word_in:str):
        """
        """
        key = {"length": r"\b(length)\b",
               "width": r"\b(width)\b",
               "height": r"\b(height)\b",
               "diameter": r"\b(d(iamet(er|re))?)\b",
               "rotation": r"\b(rotation|orientation)\b",
               "translate": r"\b(translate)\b",
               "scale": r"\b(scale)\b",
               "transformation": r"\b(transformation)\b",
               "shape": r"\b(shape|type)\b",
               "origin": r"\b((coord(inate(s)?)?)?(_|-|\s*)?location|reference|origin)\b",
               "size": r"\b(size|dim(ension(s)?)?)\b",}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def get_dim_keyword(word_in:str):
        """
        """
        key = {"length": r"\b(length)\b",
               "width": r"\b(width)\b",
               "height": r"\b(height)\b",
               "diameter": r"\b(d(iamet(er|re))?)\b",
               }
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def get_origin_keyword(word_in:str):
        """
        """
        key = {"top": r"\b(top)\b",
               "centroid": r"\b(cent(roid|re|er))\b",
               "base": r"\b(base|bottom)\b",
               }
        match = find_keyword(word_in, key)
        return match
    #
    #    
#
#
class EquipmentBasic(MapGeneralSQL):
    __slots__ = ['_url', '_component_number',
                 '_push_equipment']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(url=url)
        self._component_number = component_number
        self._push_equipment = EquipmentPush(component_number, url=url)
    #
    #
    # -----------------------------------
    #
    def __getitem__(self, name: int|str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
            return EquipmentItem(number, url=self._url)
        except ValueError:
            raise KeyError(f' Equipment {name} not valid')
    #
    # -----------------------------------
    #
    @property
    def datum(self):
        """ """
        table = (f"SELECT Coordinate.number, EquipmentPosition.datum_number \
                   FROM Equipment \
                   INNER JOIN AssetComponent ON AssetComponent.number = Equipment.component_number\
                   INNER JOIN EquipmentPosition ON AssetComponent.number = EquipmentPosition.equipment_number\
                   INNER JOIN Coordinate ON EquipmentPosition.datum_number = Coordinate.number\
                   WHERE AssetComponent.number = {self._component_number};")
        datum = self.pull(table, fetchall=False)
        # TODO: is trans required here?
        datum = self._coord(number=datum[0])
                            #transformation=datum[1])
        return datum
    #
    @property
    def coordinates(self):
        """ """
        table = (f"SELECT coord.number, \
                          EquipmentPosition.trans_number, \
                          datum.number\
                   FROM Equipment \
                   INNER JOIN AssetComponent ON AssetComponent.number = Equipment.component_number\
                   INNER JOIN EquipmentPosition ON AssetComponent.number = EquipmentPosition.equipment_number\
                   INNER JOIN Coordinate As coord ON EquipmentPosition.coord_number = coord.number \
                   INNER JOIN Coordinate As datum ON EquipmentPosition.datum_number = datum.number\
                   WHERE AssetComponent.number = {self._component_number};")
        data = self.pull(table, fetchall=False)
        #coord = self._coord(number=coord[0],
        #                    transformation=coord[1])
        ##
        #datum = self.datum
        #newcoord = list(coord[:4])
        #newcoord[1] += datum[1]
        #newcoord[2] += datum[2]
        #newcoord[3] += datum[3]
        #newcoord = Coordinates(*newcoord)
        ##
        #return CoordSystem(number=coord.number,
        #                   datum=datum.number,
        #                   Local=coord,
        #                   Global=newcoord)
        return self._coord_system(number=data[0],
                                  transformation=data[1],
                                  datum=data[2])
    #
    # -----------------------------------
    #
    #def push_equipment(self, name: str,
    #                   assembly_number: int|None=None) -> int:
    #    """ """
    #    #number = self._push_equipment(name, values,
    #    #                              assembly_number=None)
    #    #
    #    cols = ['name', 'component_number',
    #            'assembly_number']
    #    valequip = [name, self._component_number,
    #                assembly_number]
    #    number = self._push_data(table='Equipment',
    #                             cols=cols, values=valequip)
    #    return number
    #  
    #
    #
    def _get_df(self):
        """ """
        1 / 0
        table = f"SELECT AssetAssembly.*,\
                    Organization.name, Asset.name, AssetComponent.name, OrganizationStaff.name,\
                    Item.name\
                    FROM AssetAssembly\
                    INNER JOIN AssetComponent on AssetComponent.number = AssetAssembly.component_number\
                    INNER JOIN Item on Item.number = AssetAssembly.item_number\
                    INNER JOIN Asset on AssetComponent.asset_number = Asset.number\
                    INNER JOIN OrganizationAsset ON Asset.number = OrganizationAsset.asset_number\
                    INNER JOIN Organization ON Organization.number = OrganizationAsset.organization_number\
                    INNER JOIN OrganizationStaff on OrganizationStaff.organization_number = Organization.number\
                    AND AssetAssembly.component_number = {self._component_number} ;"
        data = self.pull(table, fetchall=True)
        #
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
    # -----------------------------------
    #
    def plot_vista(self, zones: list | tuple | None = None,
                   items: bool = True,
                   legend: bool = True, view: bool = True):
        """ """
        #
        if not zones:
            zones = self._items
        else:
            idx = [self._labels.index(item) for item in zones]
            zones = [self._items[x] for x in idx]
        #
        mesh = {'zone': {}, 'item': {},}
        #mesh_item = []
        for idx, number in enumerate(zones):
            name = self._labels[idx]
            zone = self.__getitem__(name)
            # get assembly
            mesh['zone'][name] = zone.get_plot()
            # get asslembly's items
            if items:
                for key, item in zone.item.items():
                    mesh['item'][key] = item.get_mesh()
        #
        if view:
            import pyvista as pv
            pv.global_theme.color_cycler = 'default'
            pl = pv.Plotter()            
            for name, item in mesh['zone'].items():
                pl.add_mesh(item,
                            label=name,
                            opacity=0.25)
            #
            for name, item in mesh['item'].items():
                pl.add_mesh(item,
                            # color='green',
                            # label=key,
                            opacity=0.50)                
            #
            if legend:
                pl.add_legend()
            #
            pl.show_axes()
            pl.show()
        else:
            return mesh
#
# -----------------------------------
#
#
class EquipmentComponentGlobal(EquipmentBasic):
    __slots__ = ['_url', '_component_number', '_push_equipment']

    def __init__(self, component_number: int, url: str):
        """
        """
        super().__init__(component_number, url=url)
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT {item} FROM Equipment \
                   WHERE component_number = {self._component_number} \
                   AND assembly_number IS NULL;"
        rows = self.pull(table, fetchall=True)
        return rows     
    #
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int|str,
                     values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Equipment {name} already exist")
        except ValueError:
            values.update({'assembly_number': None})
            self._push_equipment(name, values)
            #self.push_equipment(name, assembly_number=None)
    #
    # -----------------------------------
    #
#
#
class EquipmentZoneGlobal(EquipmentBasic):
    __slots__ = ['_url', '_component_number',
                 '_push_zone', '_zone_number']
                 #'_asset_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 #asset_number:int,
                 url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._zone_number = assembly_number
        #self._asset_number = asset_number
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        table = f"SELECT {item} FROM Equipment \
                   WHERE component_number = {self._component_number} \
                   AND assembly_number = {self._zone_number};"
        rows = self.pull(table, fetchall=True)
        return rows     
    #
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int|str,
                     values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise KeyError(f"Equipment {name} already exist")
        except ValueError:
            values.update({'assembly_number': self._zone_number})
            self._push_equipment(name, values)
            #                     assembly_number=self._zone_number)
            #self.push_equipment(name, assembly_number=self._zone_number)
    #
    # -----------------------------------
    #
#
#
class EquipmentZoneProject(EquipmentBasic):
    __slots__ = ['_url', '_component_number',
                 '_push_zone', '_zone_number']

    def __init__(self, assembly_number: int,
                 component_number: int,
                 project_number: int,
                 url: str):
        """
        """
        super().__init__(component_number, url=url)
        self._zone_number = assembly_number
        self._project_number = project_number
    #
    # -----------------------------------
    #
    def _pull_local(self, item: str = '*') -> list | tuple:
        """
        """
        #1 / 0
        table = f"SELECT Equipment.{item}\
                   FROM Equipment \
                   INNER JOIN ItemEquipment ON Equipment.number = ItemEquipment.equipment_number\
                   INNER JOIN WeightGroupItem ON WeightGroupItem.item_number = ItemEquipment.item_number\
                   INNER JOIN WeightGroup ON WeightGroupItem.group_number = WeightGroup.number\
                   WHERE Equipment.component_number = {self._component_number} \
                   AND Equipment.assembly_number = {self._zone_number}\
                   AND WeightGroup.project_number = {self._project_number};"
        rows = self.pull(table, fetchall=True)
        return rows     
    #
    # -----------------------------------
    #
    def __setitem__(self, name: int|str,
                     values: tuple|list|dict|int|str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise KeyError(f"Equipment {name} already exist")
        except ValueError:
            self._push_equipment(name, values,
                                 assembly_number=self._zone_number)
    #
    # -----------------------------------
    #
    #