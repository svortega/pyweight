# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations


# package imports
from pyweight.utils.sqlwrap.main import SQLdb, SQL_basic
from pyweight.database.main import ALMdb
from pyweight.wcm.process.project.main import Project
from pyweight.wcm.process.asset.main import AssetSetup



class WCMdb(SQL_basic):
    __slots__ = ['_url']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._wc_tables()
        self._push_footprint()
    #
    #
    def _push_footprint(self):
        """ """
        # TODO: footprint data TBD
        self.push_footprint(name='A',
                            description='Point Load 4 corners')
        self.push_footprint(name='B',
                            description='Uniform Variable Load x-axis')

        self.push_footprint(name='C',
                            description='Uniform Variable Load y-axis')

        self.push_footprint(name='D',
                            description='Uniform Distributed Load')
        #
    #
    # -----------------------------------
    #
    def _wc_tables(self):
        """ create new tables"""
        self.basic()
        #self.asset()
        self.mass()
        self.item_weight()
        self.equipment()
        self.project()
        self.group_weight()
    #
    # ---------------------------------------------
    #
    def basic(self):
        """ """
        # Geographic Coordinate System [GCS]
        #table = "CREATE TABLE IF NOT EXISTS GCS (\
        #        number INTEGER NOT NULL,\
        #        latitude DECIMAL NOT NULL,\
        #        longitude DECIMAL NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        # Coordinates
        #table = "CREATE TABLE IF NOT EXISTS Coordinate (\
        #            number INTEGER NOT NULL,\
        #            x DECIMAL NOT NULL,\
        #            y DECIMAL NOT NULL,\
        #            z DECIMAL NOT NULL,\
        #            PRIMARY KEY (number));" #system TEXT NOT NULL,\
        #self.push(table)
        #
        # Datum
        #table = "CREATE TABLE IF NOT EXISTS Datum (\
        #            number INTEGER NOT NULL,\
        #            name TEXT NOT NULL,\
        #            coord_number INTEGER NOT NULL REFERENCES Coordinates(number),\
        #            PRIMARY KEY (number));"
        #self.push(table)
        #
        # Dimension
        table = "CREATE TABLE IF NOT EXISTS Shape (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                length DECIMAL,\
                width DECIMAL,\
                height DECIMAL,\
                diameter DECIMAL,\
                origin TEXT NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Footprint
        table = "CREATE TABLE IF NOT EXISTS Footprint (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                description TEXT NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # CoG
        table = "CREATE TABLE IF NOT EXISTS CoG (\
                    number INTEGER NOT NULL,\
                    system TEXT NOT NULL,\
                    x DECIMAL NOT NULL,\
                    y DECIMAL NOT NULL,\
                    z DECIMAL NOT NULL,\
                    PRIMARY KEY (number));"
        self.push(table)
        #
        # T = Scale*Rotation*Translation
        table = "CREATE TABLE IF NOT EXISTS Transformation (\
                    number INTEGER NOT NULL,\
                    sx DECIMAL NOT NULL,\
                    sy DECIMAL NOT NULL,\
                    sz DECIMAL NOT NULL,\
                    rx DECIMAL NOT NULL,\
                    ry DECIMAL NOT NULL,\
                    rz DECIMAL NOT NULL,\
                    tx DECIMAL NOT NULL,\
                    ty DECIMAL NOT NULL,\
                    tz DECIMAL NOT NULL,\
                PRIMARY KEY (number));"
        #system TEXT NOT NULL,\
        self.push(table)
    #
    # ---------------------------------------------
    # Mass
    #
    def mass(self):
        """ """
        # Mass
        table = "CREATE TABLE IF NOT EXISTS Mass (\
                number INTEGER NOT NULL,\
                unit DECIMAL NOT NULL,\
                quantity DECIMAL NOT NULL,\
                net DECIMAL NOT NULL,\
                net_allowance DECIMAL NOT NULL,\
                cog_number INTEGER NOT NULL REFERENCES CoG(number),\
                datum_number INTEGER REFERENCES Coordinates(number),\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def item_weight(self):
        """ """
        table = "CREATE TABLE IF NOT EXISTS Item (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    component_number INTEGER NOT NULL REFERENCES AssetComponent(number),\
                    assembly_number INTEGER REFERENCES AssetAssembly(number),\
                    tag TEXT,\
                    serial_number TEXT,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Item's equipment
        table = "CREATE TABLE IF NOT EXISTS ItemEquipment (\
                number INTEGER NOT NULL,\
                item_number INTEGER NOT NULL REFERENCES Item(number),\
                equipment_number INTEGER NOT NULL REFERENCES Equipment(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Item's size
        #table = "CREATE TABLE IF NOT EXISTS ItemShape (\
        #        number INTEGER NOT NULL,\
        #        item_number INTEGER NOT NULL REFERENCES Item(number),\
        #        shape_number INTEGER NOT NULL REFERENCES Dimension(number),\
        #        trans_number INTEGER NOT NULL REFERENCES Transformation(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        # Item's Footprint
        #table = "CREATE TABLE IF NOT EXISTS ItemFootprint (\
        #        number INTEGER NOT NULL,\
        #        item_number INTEGER NOT NULL REFERENCES Item(number),\
        #        footprint_number INTEGER NOT NULL REFERENCES Footprint(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        # Item's mass
        table = "CREATE TABLE IF NOT EXISTS ItemMass (\
                    number INTEGER NOT NULL,\
                    item_number INTEGER NOT NULL REFERENCES Item(number),\
                    mass_type TEXT NOT NULL,\
                    mass_number INTEGER NOT NULL REFERENCES Mass(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Item's Location
        #table = "CREATE TABLE IF NOT EXISTS ItemCoordinate (\
        #            number INTEGER NOT NULL,\
        #            item_number INTEGER NOT NULL REFERENCES Item(number),\
        #            coord_number INTEGER NOT NULL REFERENCES Coordinate(number),\
        #            trans_number INTEGER REFERENCES Transformation(number),\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        # Item's discipline
        table = "CREATE TABLE IF NOT EXISTS ItemDiscipline (\
                number INTEGER NOT NULL,\
                item_number INTEGER NOT NULL REFERENCES Item(number),\
                discipline_number INTEGER NOT NULL REFERENCES IndustryDiscipline(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Item Status
        table = "CREATE TABLE IF NOT EXISTS ItemStatus (\
                number INTEGER NOT NULL,\
                item_number INTEGER NOT NULL REFERENCES Item(number),\
                weight_code_number INTEGER NOT NULL REFERENCES IndustryCodeWeight(number),\
                operational INTEGER ,\
                installed INTEGER,\
                project_number INTEGER REFERENCES Project(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def equipment(self):
        """ """
        table = "CREATE TABLE IF NOT EXISTS Equipment (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    component_number INTEGER NOT NULL REFERENCES AssetComponent(number),\
                    assembly_number INTEGER REFERENCES AssetAssembly(number),\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Equipment's size
        table = "CREATE TABLE IF NOT EXISTS EquipmentShape (\
                number INTEGER NOT NULL,\
                equipment_number INTEGER NOT NULL REFERENCES Equipment(number),\
                shape_number INTEGER NOT NULL REFERENCES Dimension(number),\
                trans_number INTEGER NOT NULL REFERENCES Transformation(number),\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Equipment's Footprint
        table = "CREATE TABLE IF NOT EXISTS EquipmentFootprint (\
                number INTEGER NOT NULL,\
                equipment_number INTEGER NOT NULL REFERENCES Equipment(number),\
                footprint_number INTEGER NOT NULL REFERENCES Footprint(number),\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Equipment's Location
        table = "CREATE TABLE IF NOT EXISTS EquipmentPosition (\
                    number INTEGER NOT NULL,\
                    equipment_number INTEGER NOT NULL REFERENCES Equipment(number),\
                    coord_number INTEGER NOT NULL REFERENCES Coordinate(number),\
                    trans_number INTEGER REFERENCES Transformation(number),\
                    datum_number INTEGER NOT NULL REFERENCES Coordinates(number),\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def project(self):
        """ """
        # Project
        table = "CREATE TABLE IF NOT EXISTS Project (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    owner_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        # Phase
        table = "CREATE TABLE IF NOT EXISTS ProjectPhase (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    project_number INTEGER NOT NULL REFERENCES Project(number),\
                    stage_ranking INTEGER NOT NULL ,\
                    factor DECIMAL NOT NULL,\
                    flag_installed INTEGER NOT NULL ,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        # Project's budget weights
        table = "CREATE TABLE IF NOT EXISTS ProjectWeightBudget (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    project_number INTEGER NOT NULL REFERENCES Project(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        # Project's budget weights
        table = "CREATE TABLE IF NOT EXISTS ProjectWeightBudgetItem (\
                    number INTEGER NOT NULL,\
                    weight_budget_number INTEGER NOT NULL REFERENCES ProjectWeightBudget(number),\
                    mass_type TEXT NOT NULL,\
                    mass_number INTEGER NOT NULL REFERENCES Mass(number),\
                    allowance DECIMAL NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Project breakdown structure
        table = "CREATE TABLE IF NOT EXISTS ProjectBreakdown (\
                    number INTEGER NOT NULL,\
                    project_number INTEGER NOT NULL REFERENCES Project(number),\
                    level INTEGER NOT NULL,\
                    project_predecessor INTEGER REFERENCES Project(number),\
                    active INTEGER NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Project group external
        #table = "CREATE TABLE IF NOT EXISTS ProjectGroupOperation (\
        #            number INTEGER NOT NULL,\
        #            group_number INTEGER NOT NULL REFERENCES WeightGroup(number),\
        #            factor float NOT NULL,\
        #            active INTEGER NOT NULL,\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
    #
    # ---------------------------------------------
    #
    def group_weight(self):
        """ """
        table = "CREATE TABLE IF NOT EXISTS WeightGroup (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    asset_number INTEGER NOT NULL REFERENCES Asset(number),\
                    project_number INTEGER NOT NULL REFERENCES Project(number),\
                    weight_budget_number INTEGER REFERENCES ProjectWeightBudget(number),\
                    system TEXT NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Weight Groups breakdown structure
        table = "CREATE TABLE IF NOT EXISTS WeightGroupBreakdown (\
                    number INTEGER NOT NULL,\
                    group_number INTEGER NOT NULL REFERENCES WeightGroup(number),\
                    component_number INTEGER NOT NULL REFERENCES AssetComponent(number),\
                    level INTEGER NOT NULL,\
                    group_predecessor INTEGER REFERENCES WeightGroup(number),\
                    active INTEGER NOT NULL,\
                    uncertainty_number INTEGER REFERENCES Uncertainty(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Group project's phase
        table = "CREATE TABLE IF NOT EXISTS WeightGroupPhase (\
                    number INTEGER NOT NULL,\
                    group_number INTEGER NOT NULL REFERENCES WeightGroup(number),\
                    phase_number INTEGER NOT NULL REFERENCES ProjectPhase(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Weight group items
        table = "CREATE TABLE IF NOT EXISTS WeightGroupItem (\
                    number INTEGER NOT NULL,\
                    group_number INTEGER NOT NULL REFERENCES WeightGroup(number),\
                    item_number INTEGER NOT NULL REFERENCES Item(number),\
                    number_off DECIMAL NOT NULL,\
                    factor DECIMAL NOT NULL,\
                    active INTEGER NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # ---------------------------------------------
        #
        #
    #
    # ---------------------------------------------
    #
    #def asset(self):
    #    """ """
    #    # Zone
    #    table = "CREATE TABLE IF NOT EXISTS AssetAssembly (\
    #                number INTEGER NOT NULL,\
    #                name TEXT NOT NULL,\
    #                component_number INTEGER NOT NULL REFERENCES Component(number),\
    #                item_number INTEGER NOT NULL REFERENCES Item(number),\
    #                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
    #                document_number INTEGER REFERENCES Document(number),\
    #                timestamp DATE NOT NULL,\
    #                description TEXT NOT NULL,\
    #            PRIMARY KEY (number));"
    #    self.push(table)
    #
    # -----------------------------------
    #
    def push_coordinate(self, values: list | tuple | dict | None) -> int:
        """
        Pushes a coordinate to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        newvals, transform, datum = coord_process(values)
        if  transform:
            cols = list(transform.keys())
            transform = list(transform.values())
            trans_number = self._push_data(table='Transformation',
                                           cols=cols, values=transform)
        #
        #global_coord = self.global_coordinates
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        lastrowid = self._push_data(table='Coordinate',
                                    cols=cols, values=newvals)
        return lastrowid, trans_number, datum
    #
    def push_mass(self, values:list|tuple|dict|None):
        """ """
        if isinstance(values, dict):
            newvals, mass_type = mass_process(values)
        else:
            raise IOError(' input data not valid')
        # TODO: datum should be optional?
        (coord_number,
         trans_number,
         datum_number) = self.push_cog(newvals['cog_number'])
        newvals['cog_number'] = coord_number
        newvals['datum_number'] = datum_number
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        mass_number = self._push_data(table='Mass', cols=cols,
                                      values=newvals)
        return mass_number, mass_type
    #
    def push_cog(self, values: list | tuple | dict | None) -> int:
        """
        Pushes cog to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        newvals, transform, datum = coord_process(values)
        if transform:
            cols = list(transform.keys())
            transform = list(transform.values())
            trans_number = self._push_data(table='Transformation',
                                           cols=cols, values=transform)
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        lastrowid = self._push_data(table='CoG',
                                    cols=cols, values=newvals)
        #
        return lastrowid, trans_number, datum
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
    def push_footprint(self, name:str, description:str)->int:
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
    def push_shape(self, values: list | tuple | dict)-> tuple[int,int]:
        """
        Adds dimensions of an object to the 'Dimension' table.

        This method pushes the provided dimensional data, including shape and
        orientation, into a specified table.
        """
        # push size
        trans_number = None
        newvals = {'shape':None,
                   'length':None, 'width':None, 'height':None,
                   'diameter':None, 'origin' :"centroid"}
        #
        if isinstance(values, list|tuple):
            shape = get_shape_type(values[0])
            match shape:
                case 'box':
                    newvals['shape'] = 'box'
                    newvals['length'] = values[1].value
                    newvals['width'] = values[2].value
                    newvals['height'] = values[3].value
                    trans_number = self.push_rotation(values[4])
                    newvals['origin'] = get_origin_keyword(values[5])
                case 'cylinder':
                    newvals['shape'] = 'cylinder'
                    newvals['diameter'] = values[1].value
                    newvals['height'] = values[2].value
                    trans_number = self.push_rotation(values[3])
                    #try:
                    #    newvals['orientation'] = values[3].value
                    #except KeyError:
                    #    newvals['orientation'] = 0.0
                    newvals['origin'] = get_origin_keyword(values[4])
                case 'sphere':
                    newvals['shape'] = 'sphere'
                    newvals['diameter'] = values[1].value
                    #try:
                    #    newvals['orientation'] = values[2].value
                    #except KeyError:
                    #    newvals['orientation'] = 0.0
                    trans_number = self.push_rotation(values[2])
                    newvals['origin'] = get_origin_keyword(values[3])
        elif isinstance(values, dict):
            for key, item in values.items():
                keyword = get_shape_keyword(key)
                match keyword:
                    case 'shape':
                        newvals['shape'] = get_shape_type(item)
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
                        newvals['origin'] = get_origin_keyword(item)
            # Second run
            for key, item in values.items():
                keyword = get_shape_keyword(key)
                match keyword:
                    case 'size':
                        if isinstance(item, dict):
                            for idx, step in item.values():
                                new_key = get_dim_keyword(idx)
                                newvals[new_key] = step.value
                        elif isinstance(item, list | tuple):
                            if newvals['shape'] == 'box':
                                temp = ['length', 'width', 'height']
                            elif newvals['shape'] == 'cylinder':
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
        dim_number = self._push_data(table='Shape', cols=cols, values=newvals)
        return dim_number, trans_number
    #


#
class WCdbSetup(ALMdb):
    __slots__ = ['_url',
                 '_personnel', '_organization',
                 '_industry',  '_facility', 
                 '_structure', '_industry', '_branch']

    def __init__(self, url: str):
        """
        """
        super().__init__(url=url)
        self._facility = AssetSetup(url=self._url)
#
#
class WeightControl:
    __slots__ = ['_url', '_project',
                 'db', 'db_update', 'db_setup']
    def __init__(self, url: str):
        """
        """
        #super().__init__(url=url)
        self.db = ALMdb(url=url)
        self.db_update = WCMdb(url=url)
        self.db_setup = WCdbSetup(url=url)
        self._project = Project(url=url)
    #
    # -----------------------------------
    #
    @property
    def update(self):
        """ """
        return self.db_update
    #
    # -----------------------------------
    #
    def project(self, items: list|tuple|dict|None = None):
        """ """
        return self._project
    #
    def setup(self):
        """ """
        return self.db_setup
    #
    # -----------------------------------
    #
#
#
#