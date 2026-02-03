# Copyright (c) 2020 pyweight

#
# Python stdlib imports
from __future__ import annotations
import datetime
#import os

# package imports
from pyweight.utils.sqlwrap.main import SQLdb
from pyweight.database.utils.comms import coord_process, mass_process
from pyweight.utils.textio.main import find_keyword
#
# -----------------------------------
#
class DB_table(SQLdb):
    #__slots__ = ['_url', '_db_name']
    #
    def __init__(self, db_file: str|None=None,
                 url: str|None=None):
        """
        """
        super().__init__(db_file=db_file, url=url)
    #
    # -----------------------------------
    #
    def new_tables(self):
        """ create new tables"""
        self.main_data()
        self.basic()
        self.organization()
        self.personnel()
        self.asset()
        self.assembly()
        self.area()
        self.industry()
        self.category()
        self.branch()
        self.structure()
        self.statistics()
        self.document()
        #self.item_weight()
        #self.equipment()
        #self.project()
        #self.group_weight()
    #
    # ---------------------------------------------
    #
    def basic(self):
        """ """
        # Coordinates
        table = "CREATE TABLE IF NOT EXISTS Coordinate (\
                    number INTEGER NOT NULL,\
                    system TEXT NOT NULL,\
                    x DECIMAL NOT NULL,\
                    y DECIMAL NOT NULL,\
                    z DECIMAL NOT NULL,\
                    r DECIMAL, \
                    theta DECIMAL, \
                    phi DECIMAL, \
                    PRIMARY KEY (number));" #system TEXT NOT NULL,\
        self.push(table)
        #
        # Geographic Coordinate System [GCS]
        table = "CREATE TABLE IF NOT EXISTS GCS (\
                number INTEGER NOT NULL,\
                latitude DECIMAL NOT NULL,\
                longitude DECIMAL NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)

    #
    # ---------------------------------------------
    #
    def main_data(self):
        """ """    
        # Main
        table = "CREATE TABLE IF NOT EXISTS Main (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                units TEXT NOT NULL,\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def organization(self):
        """ """
        # Organization
        table = "CREATE TABLE IF NOT EXISTS Organization (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                country TEXT,\
                address TEXT,\
                contact TEXT,\
                email TEXT,\
                telephone TEXT,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Organization's Personnel
        table = "CREATE TABLE IF NOT EXISTS OrganizationStaff (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                personnel_number INTEGER NOT NULL REFERENCES Personnel(number),\
                organization_number INTEGER NOT NULL REFERENCES Organization(number),\
                email TEXT NOT NULL,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def personnel(self):
        """ """
        # Personnel
        table = "CREATE TABLE IF NOT EXISTS Personnel (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                first_name TEXT NOT NULL,\
                middle_name TEXT,\
                last_name TEXT NOT NULL,\
                country TEXT,\
                email TEXT,\
                telephone TEXT,\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def asset(self):
        """ """
        # Facility-Asset
        table = "CREATE TABLE IF NOT EXISTS Asset (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Component
        table = "CREATE TABLE IF NOT EXISTS AssetComponent (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                asset_number INTEGER NOT NULL REFERENCES Asset(number),\
                coord_number INTEGER NOT NULL REFERENCES Coordinate(number),\
                datum_number INTEGER NOT NULL REFERENCES Coordinates(number),\
                design TEXT,\
                build_year TEXT,\
                fabrication_yard TEXT,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)   
        #
        # Asset's Organization
        table = "CREATE TABLE IF NOT EXISTS AssetOrganization (\
                number INTEGER NOT NULL,\
                asset_number INTEGER NOT NULL REFERENCES Asset(number),\
                organization_number INTEGER REFERENCES Organization(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Asset's reference
        table = "CREATE TABLE IF NOT EXISTS AssetIndustry (\
                number INTEGER NOT NULL,\
                asset_number INTEGER NOT NULL REFERENCES Asset(number),\
                industry_number INTEGER NOT NULL REFERENCES Industry(number),\
                category_number INTEGER NOT NULL REFERENCES Category(number),\
                branch_number INTEGER NOT NULL REFERENCES Branch(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Asset's reference
        table = "CREATE TABLE IF NOT EXISTS AssetStructure (\
                number INTEGER NOT NULL,\
                asset_number INTEGER NOT NULL REFERENCES Asset(number),\
                structure_number INTEGER NOT NULL REFERENCES Structure(number),\
                coord_number INTEGER NOT NULL REFERENCES Coordinates(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        # Area Code
        #table = "CREATE TABLE IF NOT EXISTS AssetArea (\
        #            number INTEGER NOT NULL,\
        #            name TEXT NOT NULL,\
        #            assembly_number INTEGER REFERENCES AssetAssembly(number),\
        #            area_number INTEGER NOT NULL REFERENCES Area(number),\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            document_number INTEGER REFERENCES Document(number),\
        #            timestamp DATE NOT NULL,\
        #            description TEXT NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
        #
        # Asset's industry
        #table = "CREATE TABLE IF NOT EXISTS AssetIndustry (\
        #        number INTEGER NOT NULL,\
        #        asset_number INTEGER NOT NULL REFERENCES Asset(number),\
        #        industry_number INTEGER NOT NULL REFERENCES Industry(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        document_number INTEGER REFERENCES Document(number),\
        #        timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        ##
        ## Asset's structure
        #table = "CREATE TABLE IF NOT EXISTS AssetCategory (\
        #        number INTEGER NOT NULL,\
        #        asset_number INTEGER NOT NULL REFERENCES Asset(number),\
        #        branch_number INTEGER NOT NULL REFERENCES CategoryBranch(number),\
        #        structure_number INTEGER NOT NULL REFERENCES CategoryStructure(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        document_number INTEGER REFERENCES Document(number),\
        #        timestamp DATE NOT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        # gcs_number INTEGER REFERENCES GCS(number),\
        #
        #table = "CREATE TABLE IF NOT EXISTS AssetLocation (\
        #        number INTEGER NOT NULL,\
        #        asset_number INTEGER NOT NULL REFERENCES Asset(number),\
        #        gcs_number INTEGER REFERENCES GCS(number),\
        #        water_depth DECIMAL,\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        document_number INTEGER REFERENCES Document(number),\
        #        timestamp DATE NOT NULL,\
        #        description TEXT,\
        #        PRIMARY KEY (number));"
        #self.push(table)
    #
    # ---------------------------------------------
    #
    def assembly(self):
        """ """
        #
        table = "CREATE TABLE IF NOT EXISTS AssetAssembly (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    component_number INTEGER NOT NULL REFERENCES Component(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        #table = "CREATE TABLE IF NOT EXISTS AssemblyItem (\
        #            number INTEGER NOT NULL,\
        #            assembly_number INTEGER NOT NULL REFERENCES Assembly(number),\
        #            item_number INTEGER NOT NULL REFERENCES Item(number),\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            document_number INTEGER REFERENCES Document(number),\
        #            timestamp DATE NOT NULL,\
        #            description TEXT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
        #table = "CREATE TABLE IF NOT EXISTS AssemblyMesh (\
        #            number INTEGER NOT NULL,\
        #            assembly_number INTEGER NOT NULL REFERENCES Assembly(number),\
        #            mesh_number INTEGER NOT NULL REFERENCES Mesh(number),\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            document_number INTEGER REFERENCES Document(number),\
        #            timestamp DATE NOT NULL,\
        #            description TEXT NULL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
    #
    # ---------------------------------------------
    #
    def area(self):
        """ """
        # Area Code
        table = "CREATE TABLE IF NOT EXISTS AssetArea (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    component_number INTEGER NOT NULL REFERENCES Component(number),\
                    assembly_number INTEGER REFERENCES AssetAssembly(number),\
                    item_number INTEGER NOT NULL REFERENCES Item(number),\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def industry(self):
        """ """    
        table = "CREATE TABLE IF NOT EXISTS Industry (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS IndustryCategory (\
                number INTEGER NOT NULL,\
                industry_number INTEGER NOT NULL REFERENCES Industry(number),\
                category_number INTEGER NOT NULL REFERENCES Category(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)        
        #
        # Discipline
        #table = "CREATE TABLE IF NOT EXISTS IndustryDiscipline (\
        #        number INTEGER NOT NULL,\
        #        name TEXT NOT NULL,\
        #        industry_number INTEGER NOT NULL REFERENCES Industry(number),\
        #        prob_dist_number INTEGER REFERENCES ProbDistribution(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        document_number INTEGER REFERENCES Document(number),\
        #        timestamp DATE NOT NULL,\
        #        description TEXT,\
        #        PRIMARY KEY (number));"
        #self.push(table)        
        #
        # Weight's status
        #table = "CREATE TABLE IF NOT EXISTS IndustryCodeWeight (\
        #            number INTEGER NOT NULL,\
        #            name TEXT NOT NULL,\
        #            industry_number INTEGER NOT NULL REFERENCES Industry(number),\
        #            factor DECIMAL NOT NULL,\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            document_number INTEGER REFERENCES Document(number),\
        #            timestamp DATE NOT NULL,\
        #            description TEXT,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
        # mass type
        #table = "CREATE TABLE IF NOT EXISTS IndustryMassType (\
        #            number INTEGER NOT NULL,\
        #            name TEXT NOT NULL,\
        #            industry_number INTEGER NOT NULL REFERENCES Industry(number),\
        #            variable_weight INTEGER NOT NULL,\
        #            originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #            document_number INTEGER REFERENCES Document(number),\
        #            timestamp DATE NOT NULL,\
        #            description TEXT,\
        #        PRIMARY KEY (number));"
        #self.push(table)
    #
    # ---------------------------------------------
    #
    def category(self):
        """ """    
        # Asset Category 
        table = "CREATE TABLE IF NOT EXISTS Category (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS CategoryBranch (\
                number INTEGER NOT NULL,\
                category_number INTEGER NOT NULL REFERENCES Category(number),\
                branch_number INTEGER NOT NULL REFERENCES Branch(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def branch(self):
        """ """
        #
        table = "CREATE TABLE IF NOT EXISTS Branch (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)        
        #
        # Discipline
        table = "CREATE TABLE IF NOT EXISTS BranchDiscipline (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                branch_number INTEGER NOT NULL REFERENCES Branch(number),\
                prob_dist_number INTEGER REFERENCES ProbDistribution(number),\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)        
        #
        # Weight's status
        table = "CREATE TABLE IF NOT EXISTS BranchCodeWeight (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    branch_number INTEGER NOT NULL REFERENCES Branch(number),\
                    factor DECIMAL NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)        
        #
        # mass type
        table = "CREATE TABLE IF NOT EXISTS BranchMassType (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    branch_number INTEGER NOT NULL REFERENCES Branch(number),\
                    variable_weight INTEGER NOT NULL,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)        
        #
        #
        #table = "CREATE TABLE IF NOT EXISTS CategoryStructure (\
        #        number INTEGER NOT NULL,\
        #        category_number INTEGER NOT NULL REFERENCES Category(number),\
        #        structure_number INTEGER NOT NULL REFERENCES Structure(number),\
        #        originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
        #        document_number INTEGER REFERENCES Document(number),\
        #        timestamp DATE NOT NULL,\
        #        description TEXT,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
        # location_number INTEGER NOT NULL REFERENCES CategoryLocation(number),\
        #
        ##
        #table = "CREATE TABLE IF NOT EXISTS CategoryOffshore (\
        #        number INTEGER NOT NULL,\
        #        name TEXT NOT NULL,\
        #        category_number INTEGER NOT NULL REFERENCES Category(number),\
        #        asset_type TEXT NOT NULL,\
        #        gcs_number INTEGER REFERENCES GCS(number),\
        #        water_depth DECIMAL,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
        #
        #table = "CREATE TABLE IF NOT EXISTS CategoryMarine (\
        #        number INTEGER NOT NULL,\
        #        name TEXT NOT NULL,\
        #        category_number INTEGER NOT NULL REFERENCES Category(number),\
        #        asset_type TEXT NOT NULL,\
        #        class TEXT,\
        #        lm FLOAT NOT NULL,\
        #        ipe FLOAT NOT NULL,\
        #        bm FLOAT NOT NULL,\
        #        hdu FLOAT NOT NULL,\
        #        hdm FLOAT NOT NULL,\
        #        draught_CWL FLOAT NOT NULL,\
        #        draught_scantling FLOAT NOT NULL,\
        #        displacement FLOAT NOT NULL,\
        #        passengers INTEGER ,\
        #        crew INTEGER ,\
        #        cars INTEGER ,\
        #        containers INTEGER ,\
        #        gross_tonnage FLOAT ,\
        #        net_tonnage FLOAT ,\
        #        dead_weight FLOAT NOT NULL,\
        #        main_engine_power FLOAT,\
        #        engines INTEGER,\
        #        ime FLOAT ,\
        #        om FLOAT,\
        #        propeller_diameter FLOAT,\
        #        hull_material TEXT,\
        #        ice_class TEXT,\
        #        block_coefficient FLOAT,\
        #        PRIMARY KEY (number));"
        #self.push(table)
        #
    #
    # ---------------------------------------------
    #
    def structure(self):
        """ """
        #        
        table = "CREATE TABLE IF NOT EXISTS Structure (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                operation TEXT NOT NULL,\
                type_number INTEGER REFERENCES StructureType(number),\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        #
        table = "CREATE TABLE IF NOT EXISTS StructureType (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS StructureOffshore (\
                number INTEGER NOT NULL,\
                structure_number INTEGER NOT NULL REFERENCES Structure(number),\
                gcs_number INTEGER REFERENCES GCS(number),\
                water_depth DECIMAL NOT NULL,\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS StructureOnshore (\
                number INTEGER NOT NULL,\
                structure_number INTEGER NOT NULL REFERENCES Structure(number),\
                gcs_number INTEGER REFERENCES GCS(number),\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS StructureMarine (\
                number INTEGER NOT NULL,\
                structure_number INTEGER NOT NULL REFERENCES Structure(number),\
                class TEXT NOT NULL,\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
        #
        table = "CREATE TABLE IF NOT EXISTS StructureAerospace (\
                number INTEGER NOT NULL,\
                structure_number INTEGER NOT NULL REFERENCES Structure(number),\
                class TEXT NOT NULL,\
                originator_number INTEGER REFERENCES OrganizationStaff(number),\
                document_number INTEGER REFERENCES Document(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def statistics(self):
        """ """    
        # Probability Distribution
        table = "CREATE TABLE IF NOT EXISTS Uncertainty (\
                    number INTEGER NOT NULL,\
                    name TEXT NOT NULL,\
                    mean float,\
                    standard_dev float,\
                    alpha float,\
                    beta float,\
                    originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                    document_number INTEGER REFERENCES Document(number),\
                    timestamp DATE NOT NULL,\
                    description TEXT,\
                    PRIMARY KEY (number));"
        self.push(table)
    #
    # ---------------------------------------------
    #
    def document(self):
        """ """    
        # Document background
        table = "CREATE TABLE IF NOT EXISTS Document (\
                number INTEGER NOT NULL,\
                name TEXT NOT NULL,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                timestamp DATE NOT NULL,\
                PRIMARY KEY (number));"
        self.push(table)
        # Document Item background
        table = "CREATE TABLE IF NOT EXISTS DocumentItem (\
                number INTEGER NOT NULL,\
                document_number INTEGER NOT NULL REFERENCES Document(number),\
                title TEXT NOT NULL,\
                revision TEXT ,\
                metadata TEXT,\
                originator_number INTEGER NOT NULL REFERENCES OrganizationStaff(number),\
                timestamp DATE NOT NULL,\
                description TEXT,\
                PRIMARY KEY (number));"
        self.push(table)
    #   
#
class DB_push:
    #__slots__ = ['_url', '_db_name']
    #
    #def __init__(self, db_file: str|None=None,
    #             url: str|None=None):
    #    """
    #    """
    #    super().__init__(db_file=db_file, url=url)
    #    self.new_tables()
    #
    # -----------------------------------
    #
    #def create_new_db(self):
    #    """ """
    #    self.new_tables()
    #    today = datetime.date.today().isoformat()
    #    self.push_main(name=self._db_name, date=today)
    #
    def if_exists(self, table: str, tag: str, item: str | int | float):
        """"""
        if isinstance(item, str):
            table = f"SELECT EXISTS(SELECT 1 FROM {table} WHERE {tag}= '{item}' LIMIT 1);"
        else:
            table = f"SELECT EXISTS(SELECT 1 FROM {table} WHERE {tag}= {item} LIMIT 1);"

        rows = self.pull(table)
        return rows[0]
    #
    # -----------------------------------
    #
    #
    def push_main(self, name:str, date:str, units:str='SI'):
        """

        :return:
        """
        coordinates = [name, date, units]
        cols = ['name', 'timestamp',  'units']
        lastrowid = self._push_data(table='Main', cols=cols, values=coordinates)
        return lastrowid
    #
    def push_organization(self, name:str,
                          description:str,
                          country:str,
                          address:str,
                          contact:str,
                          email:str,
                          telephone:str|None=None):
        """ """
        cols = ['name', 'description', 'country', 'address', 'contact', 'email', 'telephone']
        values = [name, description, country, address, contact, email, telephone]
        self._push_data(table='Organization', cols=cols, values=values)
    #
    def push_resource(self, name:str, 
                        organization:str,
                        email:str|None=None):
        """
        """
        table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        rows = self.pull(table)
        org_number = rows[0]
        values = [name,  email, org_number]
        cols = ['name',  'email', 'organization_number']
        self._push_data(table='Resource', cols=cols, values=values)
    #
    def push_project_phase(self, project_number: int,
                           facility: str,
                           component: list,
                           organization:str,
                           phase:str,
                           start: str|None,
                           end: str|None,
                           originator:str,
                           date:str|None=None):
        """
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]        
        #
        table = f"SELECT Facility.number FROM Facility, Organization \
                    WHERE Facility.name = '{facility}' AND Organization.name = '{organization}' ;"
        asset_number = self.pull(table)[0]
        #
        component_number = []
        for item in component:
            table = f"SELECT Component.number \
                      FROM Facility, Component \
                      WHERE Component.facility_number = Facility.number\
                      AND Facility.number = {asset_number} \
                      AND Component.name = '{item}';"
            component_number.append(self.pull(table)[0])
        #
        table = f"SELECT number FROM Phase WHERE name = '{phase}';"
        phase_number = self.pull(table)[0]        
        #
        for item in component_number:
            cols = ['project_number', 'component_number', 'phase_number',
                    'start', 'end', 'originator_number', 'timestamp']
            values = [project_number, item, phase_number, start, end,
                      originator_number, date]
            self._push_data(table='ProjectPhase', cols=cols, values=values)
    
    def push_project(self, name:str, 
                     phase:str,
                     owner:str,
                     organization:str,
                     facility: str,
                     description:str,
                     originator:str,
                     component: str|list|None = None,
                     start: str|None = None,
                     end: str|None = None,
                     date:str|None=None):
        """
        phase : conceptual/feed/detail/construction/installation/operation/decommissioning
        """
        if not date:
            date = datetime.datetime.now().isoformat()         
        #
        #table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        #originator_number = self.pull(table)[0]        
        #
        table = f"SELECT number FROM Resource WHERE name = '{owner}';"
        owner_number = self.pull(table)[0]
        #
        # get region number:
        #table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        #sub_number = self.pull(table)[0]
        #
        if not component:
            table = f"SELECT Component.name \
                      FROM Facility, Component \
                      WHERE Component.facility_number = Facility.number\
                      AND Facility.name = '{facility}'\
                      AND Facility.organization_number = {owner_number} ;"
            comp_name = self.pull(table, fetchall=True)
            component = [item[0] for item in comp_name]
        elif isinstance(component, str):
            component = [component]
        #       
        #
        cols = ['name', 'owner_number', 'description']
        values = [name, owner_number, description]
        project_number = self._push_data(table='Project', cols=cols, values=values)
        #
        self.push_project_phase(project_number, facility, component,
                                organization, phase, start, end,
                                originator, date)
    #
    #
    #
    def push_facility(self, name:str,
                      category:str,
                      organization:str, 
                      coordinates:list,
                      GCS:list,
                      description:str,
                      originator: str,
                      LAT:float|None = None,
                      documents:list|None=None,
                      date:str|None=None                      
                      ):
        """
        name : Facility name
        structure : fixed/floating
        LAT : Water depth
        GCS : Geographic Coordinate System [latitude, longitude, description, units] 
        coordinates : [x, y, z, system (global/local), reference, description]
        """
        if not date:
            date = datetime.datetime.now().isoformat()        
        # get region number:
        table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        rows = self.pull(table)
        sub_number = rows[0]
        #
        # Originator
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]
        #
        # push document items
        document_number = self.push_document(name=name,
                                             originator=originator,
                                             items=documents)        
        #
        # get structure
        #table = f"SELECT number from Category WHERE name = '{structure}' ;"
        #rows = self.pull(table)
        #cat_number = rows[0]
        #
        # TODO: 
        if category.lower() in ['offshore']:
            category = 'Offshore'        
        #
        gcs_number = self.push_GCS(*GCS)
        #coord_number = self.push_coordinate(*coordinates)
        #
        cols = ['name', 'structure', 'organization_number',
                'gcs_number', 'originator_number', 'document_number',
                'timestamp', 'description']
        values = [name, category, sub_number, gcs_number,
                  originator_number, document_number,
                  date, description]
        
        #query= dict(zip(cols, values))
        #values = ', :'.join(cols)
        #table = f"INSERT INTO Asset(" + ', '.join(cols)
        #table += ") VALUES(:" + values + ");"
        #self.push(table, query)
        asset_number = self._push_data(table='Facility', cols=cols, values=values)
        #
        # TODO : fix shortcut
        match category:
            case 'Offshore':
                self.push_offshore(facility_number=asset_number,
                                   asset_type='fixed',
                                   LAT=LAT,
                                   coordinates=coordinates,
                                   description=description,
                                   )
            case 'Marine':
                1 / 0
            
            case 'Aerospace':
                1 / 0
            
            case _:
                raise IOError(f'Category {category} not valid')

    #
    def push_category(self, name:str,
                      description:str,
                      branch_number:int|None=None,
                      structure_number:int|list|None=None,
                      originator: str|None=None,
                      date: str|None=None
                      ):
        """ """
        #
        if not date:
            date = datetime.datetime.now().isoformat()          
        #
        originator_number = None
        if originator:
            table = f"SELECT number FROM Resource WHERE name = '{originator}';"
            originator_number = self.pull(table)[0]
        #
        cols = ['name', 'originator_number', 'timestamp', 'description']
        values = [name, originator_number, description, date]
        cat_number =self._push_data(table='Category',
                                    cols=cols, values=values)
        #
        if branch_number:
            cols = ['category_number', 'branch_number', 'description']
            values = [cat_number, branch_number, description]
            self._push_data(table='CategoryBranch',
                            cols=cols, values=values)
        #
        if structure_number:
            if isinstance(structure_number, int):
                cols = ['category_number', 'structure_number', 'description']
                values = [cat_number, structure_number, description]
                self._push_data(table='CategoryStructure',
                                cols=cols, values=values)
            elif isinstance(structure_number, list):
                #structure_list = []
                for item in structure_number:
                    cols = ['category_number', 'structure_number', 'description']
                    values = [cat_number, item, description]
                    self._push_data(table='CategoryStructure',
                                    cols=cols, values=values)

    #
    def push_branch(self, name: str,
                       description: str,
                       originator: str | None = None,
                       document: str | None = None,
                       date: str | None = None
                       ):
        """ """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        originator_number = None
        if originator:
            table = f"SELECT number FROM Resource WHERE name = '{originator}';"
            originator_number = self.pull(table)[0]
        #
        doc_number = None
        if document:
            table = f"SELECT number FROM Document WHERE name = '{document}';"
            doc_number = self.pull(table)[0]        
        #
        cols = ['name', 'originator_number', 'document_number', 
                'timestamp', 'description']
        values = [name, originator_number, doc_number, 
                  date, description]
        number = self._push_data(table='Branch',
                                 cols=cols, values=values)
        return number
    #
    def push_structure(self, name:str,
                       description: str,
                       originator: str | None = None,
                       document: str | None = None,
                       date: str | None = None
                       ):
        """ """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        originator_number = None
        if originator:
            table = f"SELECT number FROM Resource WHERE name = '{originator}';"
            originator_number = self.pull(table)[0]
        #
        #
        doc_number = None
        if document:
            table = f"SELECT number FROM Document WHERE name = '{document}';"
            doc_number = self.pull(table)[0]           
        #
        cols = ['name', 'originator_number', 'document_number',
                'timestamp', 'description']
        values = [name, originator_number, doc_number, 
                  date, description]
        number =self._push_data(table='Structure',
                                cols=cols, values=values)
        return number
    #
    # -----------------------------------
    #
    #
    def push_discipline(self, name:str, code:str,
                        originator: str,
                        description:str|None=None,
                        document:str|None=None,
                        date:str|None=None):
        """"""
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        document_number = None
        if document:
            1/0
        #
        # Originator
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]
        #
        #groupset_number = self.push_group(name, description='Discipline')
        #
        values = [name, code, description, document_number,
                  originator_number, date]
        cols = ['name', 'code', 'description', 'document_number',
                'originator_number', 'timestamp']
        self._push_data(table='Discipline', cols=cols, values=values)

    def push_GCS(self, latitude:float, longitude:float, # z:float,
                    units:str='degrees')->int:
        """ 
        """
        coordinates = [latitude, longitude, units]
        cols = ['latitude', 'longitude', 'units']
        lastrowid = self._push_data(table='GCS', cols=cols, values=coordinates)
        return lastrowid
    #
    #def push_coordinate(self, x:float, y:float, z:float, system:str,
    #                    reference:str='centroid')->int:
    #    """
    #    Pushes a coordinate to the database.
    #
    #    This method stores a provided coordinate along with its associated metadata
    #    into a database table. The metadata includes the coordinate system, an optional
    #    reference string, and an optional description. The operation returns the unique
    #    identifier of the inserted record.
    #
    #    :param x: The x-coordinate to be stored.
    #    :type x: float
    #    :param y: The y-coordinate to be stored.
    #    :type y: float
    #    :param z: The z-coordinate to be stored.
    #    :type z: float
    #    :param system: The coordinate system (global/local).
    #    :type system: str
    #    :param reference: Position of the CoG (centroid/base/top/corner/etc).
    #        Defaults centroid.
    #    :type reference: str
    #    :rtype: int
    #    """
    #    #if not date:
    #    #    date = datetime.datetime.now().isoformat()
    #    values = [x, y, z, system, reference]
    #    cols = ['x', 'y', 'z', 'system', 'reference',]
    #    lastrowid = self._push_data(table='Coordinate', 
    #                                cols=cols, values=values)
    #    return lastrowid
    #
    #def push_document_item(self,
    #                       name:str,
    #                       originator: str, 
    #                       title:str,
    #                       revision:str|None=None, 
    #                       metadata:str|None=None,
    #                       date:str|None=None,
    #                       description:str|None=None):
    #    """
    #    [document_number, name, revision, description, metadata, date]
    #    """
    #    if not date:
    #        date = datetime.datetime.now().isoformat()
    #    # document
    #    table = f"SELECT number FROM Document WHERE name = '{name}';"
    #    document_number = self.pull(table)[0]        
    #    # Originator
    #    table = f"SELECT number FROM Resource WHERE name = '{originator}';"
    #    originator_number = self.pull(table)[0]
    #    #
    #    items = [document_number, title, revision, metadata,
    #             originator_number, date, description]
    #    cols = ['document_number', 'title', 'revision', 
    #            'metadata','originator_number', 'timestamp', 'description']
    #    lastrowid = self._push_data(table='DocumentItem', cols=cols, values=items)
    #    return lastrowid
    #
    #def push_document(self, name:str, items:list, originator: str):
    #    """
    #    reference : str
    #    items:list = [name, revision, description, metadata, date]
    #    """
    #    # push documents
    #    values = [name]
    #    cols = ['name']
    #    doc_number = self._push_data(table='Document', cols =cols, values=values)
    #    # push document items
    #    rowsid = []
    #    if  isinstance(items[0], list):
    #        for item in items:
    #            rowsid.append(self.push_document_item(name, originator, *item))
    #    else:
    #        rowsid.append(self.push_document_item(name, originator, *items))
    #    #
    #    return doc_number
    #
    #
    def push_document_item(self,
                           document_number: int,
                           originator_number: int,
                           title: str,
                           revision: str | None = None,
                           metadata: str | None = None,
                           date: str | None = None,
                           description: str | None = None):
        """
        [document_number, name, revision, description, metadata, date]
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        # document
        items = [document_number, title, revision, metadata,
                 originator_number, date, description]
        cols = ['document_number', 'title', 'revision',
                'metadata', 'originator_number', 'timestamp', 'description']
        lastrowid = self._push_data(table='DocumentItem', cols=cols, values=items)
        return lastrowid
    #
    def push_document(self, name: str, items: list, originator_number: int):
        """
        reference : str
        items:list = [name, revision, description, metadata, date]
        """
        date = datetime.datetime.now().isoformat()
        # push documents
        values = [name, originator_number, date]
        cols = ['name', 'originator_number', 'timestamp']
        doc_number = self._push_data(table='Document', cols=cols, values=values)
        # push document items
        rowsid = []
        if isinstance(items[0], list):
            for item in items:
                rowsid.append(self.push_document_item(doc_number, originator_number, *item))
        else:
            rowsid.append(self.push_document_item(doc_number, originator_number, *items))
        #
        return doc_number
    #
    # -----------------------------------
    #
    def push_item_dimension(self, item_number:int,
                            originator_number: int,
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
        values = [length, width, height, orientation]
        cols = ['length', 'width', 'height', 'orientation']
        dim_number = self._push_data(table='Dimension', cols=cols, values=values)

        values = [item_number, dim_number, date, originator_number]
        cols = ['item_number', 'dimension_number', 'timestamp', 'originator_number']
        lastrowid = self._push_data(table='ItemDimension', cols=cols, values=values)
        return lastrowid

    def push_item_coordinate(self, item_number:int,
                             originator_number: int,
                             date:str, 
                             coordinates:list,
                             max_coordinates: list|None = None, 
                             min_coordinates: list|None = None):
        """
        coordinates, description, date
        coordinates: [Northing (x), Easting (y), Elevation (z), system (global/local)]
        """
        #if not date:
        #    date = datetime.datetime.now().isoformat()
        # Push coordinates
        #
        coord_number = self.push_coordinate(coordinates)
        #
        # Max coordinates extension (floaters)
        max_coord_number = None
        if max_coordinates:
            max_coord_number = self.push_coordinate(max_coordinates)
        #
        # Min coordinates extension (floaters)
        min_coord_number = None
        if min_coordinates:
            min_coord_number = self.push_coordinate(min_coordinates)        
        #
        #
        cols = ['item_number', 'coord_number', 'max_coord_number',
                'min_coord_number', 'timestamp', 'originator_number']
        values = [item_number, coord_number, max_coord_number, 
                  min_coord_number, date, originator_number]
        lastrowid = self._push_data(table='ItemCoordinate', cols=cols, values=values)
        return lastrowid
    
    #def push_item_mass(self, item_number:int,
    #                   originator_number: int,
    #                   date:str, 
    #                   mass_type:str,
    #                   mass:float,
    #                   status: str,
    #                   CoG:list, 
    #                   quantity: float,
    #                   units_quantity: str,
    #                   net_allowance: float, 
    #                   ):
    #    """
    #    :param mass: [mass, x, y, z, system, reference, description]]
    #    :param item_number:
    #    :param mass_type:str (unit, dry, variable, etc.)
    #    :param date: str (formatted as an ISO-8601)
    #    :return:
    #    """
    #    #
    #    #if not date:
    #    #    date = datetime.datetime.now().isoformat()
    #    # push CoG
    #    #if not CoG:
    #    #    CoG = [0.0,0.0,0.0, 'local', 'centroid']
    #    coord_number = self.push_coordinate(CoG)
    #    # Push mass
    #    cols = ['mass', 'coord_number']
    #    values = [ mass, coord_number]
    #    mass_number = self._push_data(table='Mass', cols=cols, values=values)
    #    #
    #    table = f"SELECT number FROM Status WHERE name = '{status}';"
    #    status_number = self.pull(table)[0]        
    #    #
    #    cols = ['item_number', 'mass_type', 'mass_number', 'status_number',
    #            'quantity', 'units_quantity', 'net_allowance', 
    #            'timestamp', 'originator_number']
    #    values = [item_number, mass_type, mass_number, status_number,
    #              quantity, units_quantity, net_allowance, 
    #              date, originator_number]
    #    lastrowid = self._push_data(table='ItemMass', cols=cols, values=values)
    #    #
    #    return lastrowid
    ##
    ##
    #def push_item_footprint(self, item_number:int,
    #                        originator_number: int,
    #                        date:str, 
    #                        footprint:str):
    #    """ """
    #    #1 / 0
    #    #if not date:
    #    #    date = datetime.datetime.now().isoformat()
    #    #
    #    # push footprint
    #    #cols = ['type']
    #    #values = [foot_type]
    #    #foot_number = self._push_data(table='Footprint', cols=cols, values=values)
    #    #
    #    table = f"SELECT number FROM Footprint WHERE name = '{footprint}';"
    #    foot_number = self.pull(table)[0]
    #    if not foot_number:
    #        raise IOError('footprint id: {footprint} not valid')
    #    #
    #    cols = ['item_number', 'footprint_number', 'timestamp', 'originator_number']
    #    values = [item_number, foot_number, date, originator_number]
    #    lastrowid = self._push_data(table='ItemFootprint', cols=cols, values=values)
    #    return lastrowid
    ##
    ##
    #def push_group(self, name: str, ranking: int, description: str|None):
    #    """ A post in the breakdown structure that can contain weight items"""
    #    values = [name, ranking, description]
    #    cols = ['name', 'ranking', 'description']
    #    lastrowid = self._push_data(table='GroupSet', cols=cols, values=values)
    #    return lastrowid     
    ##
    ##
    #def push_item(self, name:str,
    #              project:str,
    #              discipline: str|int|None, # None to be removed
    #              assembly: str|None,
    #              originator: str,
    #              weight:list,
    #              size:list,
    #              footprint:list,
    #              location:list,
    #              documents:list,
    #              description: str,
    #              date:str|None=None):
    #    """
    #    [name, discipline, mass, dimension, footprint, location, documents, description, date]
    #    name: str = item id/tag/name
    #    description:str
    #    tag:str
    #    weight: list|list[list] = [item_number, mass_type, mass, CoG, date, description]
    #    size: list = [length, width, height, orientation, date, description]
    #    footprint: list = [type, date, description]
    #    location: [Northing (x), Easting (y), Elevation (z), system (global/local)]
    #    :param date: The timestamp when the item size is recorded.
    #                  If not provided, the current timestamp is used.
    #                  Formatted as an ISO 8601 string.
    #    :param description: Optional descriptive information about the item.
    #    """
    #    if not date:
    #        date = datetime.datetime.now().isoformat()
    #    # push document items
    #    #document_number = self.push_document(name=name,
    #    #                                     originator=originator,
    #    #                                     items=documents)
    #    # discipline
    #    if not discipline: # Will be removed as discipline is not optional
    #        discipline_number = 0
    #    else:
    #        table = f"SELECT number FROM Discipline WHERE name = '{discipline}';"
    #        discipline_number = self.pull(table)[0]
    #    # Originator
    #    table = f"SELECT number FROM Resource WHERE name = '{originator}';"
    #    originator_number = self.pull(table)[0]
    #    #
    #    table = f"SELECT number FROM Project WHERE name = '{project}';"
    #    project_number = self.pull(table)[0]
    #    #
    #    assembly_number = 0
    #    if assembly:
    #        table = f"SELECT number FROM Assembly WHERE name = '{assembly}';"
    #        assembly_number = self.pull(table)[0]            
    #    #
    #    number_off = 1
    #    # set items main data
    #    values = [name, project_number, discipline_number, assembly_number, 
    #              number_off, description]
    #    cols = ['name', 'project_number', 'discipline_number', 'assembly_number', 
    #            'number_off','description']
    #    item_number = self._push_data(table='Item', cols=cols, values=values)
    #    #
    #    #
    #    # set location
    #    self.push_item_coordinate(item_number, originator_number, date, location)         
    #    # set item size 
    #    self.push_item_dimension(item_number, originator_number, date, *size)
    #    # set footprint
    #    self.push_item_footprint(item_number, originator_number, date, *footprint)       
    #    #
    #    # Set weight
    #    self.push_item_mass(item_number=item_number,
    #                        originator_number=originator_number,
    #                        date=date,
    #                        mass_type=weight[0],
    #                        mass=weight[1],
    #                        status=weight[2],
    #                        CoG=weight[3],                             
    #                        quantity=weight[4],
    #                        units_quantity=weight[5],
    #                        net_allowance=weight[6])
    #    #
    #    return item_number
    #
    # -----------------------------------
    #
    def push_assembly(self, name:str,
                      project:str,
                      facility:str,
                      component: str,
                      organization:str,
                      originator:str,
                      remarks:str, 
                      coordinates:list, 
                      size:list,
                      footprint: list,
                      #group: str, 
                      documents:list|None=None,
                      mass:list|None=None,
                      date:str|None=None):
        """
        name: Zone id
        tag: 
        facility: Facility id
        organization: Region id
        remarks: general Zone information
        coordinates: [Northing (x), Easting (y), Elevation (z), system (global/local)]
        size: [length, width, height, orientation, description]
        mass: [mass_type, weight, cog[x, y, z] reference, date, description]
        documents: [reference documentation]
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        #coord_number = self.push_coordinate(*coordinates)
        # [mass_type, weight, cog, reference('centre'), date, description,
        #  quantity, units_quantity, net_allowance]
        if not mass:
            mass = ['unit', 0.0, 'estimated', [0.0, 0.0, 0.0, 'local', 'centroid'],
                    1, 1, 1]
        # Item
        item_number = self.push_item(name=name,
                                     project=project,
                                     discipline='Assembly',
                                     assembly=None, 
                                     originator=originator,
                                     description=remarks,                                     
                                     weight=mass,
                                     footprint=footprint,
                                     size=size,
                                     location=coordinates,
                                     documents=documents,
                                     date=date)
        #
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]
        #
        table = f"SELECT Facility.number FROM Facility, Organization \
                    WHERE Facility.organization_number = Organization.number \
                    AND Facility.name = '{facility}' \
                    AND Organization.name = '{organization}' ;"
        asset_number = self.pull(table)[0]
        #
        table = f"SELECT Component.number FROM Component \
                    WHERE Component.name = '{component}'\
                    AND Component.facility_number = {asset_number}  ;"
        component_number = self.pull(table)[0]        
        #
        #try:
        #    table = f"SELECT number FROM GroupSet WHERE name = '{group}';"
        #    group_number = self.pull(table)[0]
        #except TypeError:
        #    group =  'Assembly'
        #    group_number = self.push_group(name=group, description='Assembly')
        #
        data = [name, component_number, item_number,
                date, originator_number, remarks]
        cols = ['name', 'component_number', 'item_number',
                'originator_number', 'timestamp', 'remarks']
        self._push_data(table='Assembly', cols=cols, values=data)

    # -----------------------------------       
    #
    #
    def push_weight_group(self, name: str,
                          organization: str,
                          project: str,
                          facility: str,
                          component: str,
                          originator:str,
                          description: str, 
                          factor: float = 1.0, 
                          dependency: str|None = None, 
                          ranking: int = 1, 
                          date: str|None = None
                          ):
        """ A post in the breakdown structure that can contain weight items"""
        if not date:
            date = datetime.datetime.now().isoformat()        
        #
        table = f"SELECT number FROM Project WHERE name = '{project}';"
        project_number = self.pull(table)[0]
        #
        table = f"SELECT Facility.number FROM Facility, Organization \
                    WHERE Facility.organization_number = Organization.number \
                    AND Facility.name = '{facility}' \
                    AND Organization.name = '{organization}' ;"
        asset_number = self.pull(table)[0]        
        #
        table = f"SELECT Component.number FROM Component \
                    WHERE Component.name = '{component}'\
                    AND Component.facility_number = {asset_number}  ;"
        component_number = self.pull(table)[0]
        #
        table = f"SELECT number FROM Resource WHERE name = '{originator}';"
        originator_number = self.pull(table)[0]        
        #
        #try:
        #    table = f"SELECT number FROM GroupSet WHERE name = '{name}';"
        #    groupset_number = self.pull(table)[0]
        #except TypeError:
        #    groupset_number = self.push_group(name, description)
        #
        #lastrowid = None
        #if weight:
        #    table = f"SELECT number FROM Weight WHERE name = '{weight}';"
        #    weight_number = self.pull(table)[0]
        #    #
        #    group_dependency = None
        #    if dependency:
        #        table = f"SELECT number FROM GroupSet WHERE name = '{dependency}';"
        #        group_dependency = self.pull(table)[0]        
        #    #
        #    values = [name, weight_number, groupset_number, group_dependency,
        #              ranking, factor, description]
        #    cols = ['name', 'weight_number', 'groupset_number', 'group_dependency',
        #            'ranking', 'factor', 'description']
        #    lastrowid = self._push_data(table='WeightGroup', cols=cols, values=values)
        #
        #
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        dependency_number = None
        if dependency:
            dependency_number
            ranking = ranking_prev + 1
            1 / 0
        #
        data = [name, project_number, component_number,
                factor, dependency_number, 
                ranking, originator_number, date, description]
        cols = ['name', 'project_number', 'component_number',
                'factor', 'weightgroup_dependency', 
                'ranking', 'originator_number', 'timestamp', 'description']
        lastrowid = self._push_data(table='WeightGroup', cols=cols, values=data)        
        #
        return lastrowid
    #
    def push_weight_item(self, name:str,
                          item: list, 
                          date:str|None=None):
        """ """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        data = [name, date]
        cols = ['name', 'timestamp',]
        lastrowid = self._push_data(table='WeightItem', cols=cols, values=data)        
        #
        return lastrowid
    #
    # -----------------------------------
    #
    def push_coordinate(self, values: list | tuple | dict | None,
                        coord_system: str = 'cartesian') -> int:
        """
        Pushes a coordinate to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        newvals, transform, datum = coord_process(values, coord_system)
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
    def push_mass(self, values:list|tuple|dict|None,
                  coord_system: str = 'cartesian'):
        """ """
        if isinstance(values, dict):
            newvals, mass_type = mass_process(values)
        else:
            raise IOError(' input data not valid')
        # TODO: datum should be optional?
        (coord_number,
         trans_number,
         datum_number) = self.push_cog(newvals['cog_number'],
                                       coord_system=coord_system)
        newvals['cog_number'] = coord_number
        newvals['datum_number'] = datum_number
        #
        cols = list(newvals.keys())
        newvals = list(newvals.values())
        mass_number = self._push_data(table='Mass', cols=cols,
                                      values=newvals)
        return mass_number, mass_type
    #
    def push_cog(self, values: list | tuple | dict | None,
                 coord_system: str) -> int:
        """
        Pushes cog to the database.

        (x, y, z, system, reference)
        """
        trans_number = None
        newvals, transform, datum = coord_process(values, coord_system)
        if transform:
            cols = list(transform.keys())
            transform = list(transform.values())
            trans_number = self._push_data(table='Transformation',
                                           cols=cols, values=transform)
        #
        #newvals.pop('system')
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
class DB_update:
    #__slots__ = ['_url', '_db_name']
    #
    #def __init__(self, db_file: str | None = None,
    #                 url: str | None = None):
    #    """
    #    """
    #    super().__init__(db_file=db_file, url=url)
    #
    def update_organization(self, name:str,
                            description:str|None=None,
                            country:str|None=None,
                            address:str|None=None,
                            contact:str|None=None,
                            email:str|None=None,
                            telephone:str|None=None):
        """"""
        flag = self.if_exists(table='Organization', tag='name', item=name)
        cols = ['description', 'country', 'address', 'contact', 'email', 'telephone']
        values = [description, country, address, contact, email, telephone]

        if flag:
            for x, item in enumerate(values):
                if not item:
                    continue
                table = f'UPDATE Organization SET {cols[x]} = {item}\
                          WHERE name = {name} ;'
                self.push(table)
        else:
            self.push_organization(name, description, country,
                                   address, contact, email, telephone)
    #
    def update_resource(self, name:str,
                        organization:str,
                        email:str|None=None):
        """
        """
        # get org number:
        table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        rows = self.pull(table)
        org_number = rows[0]
        #
        table = f"SELECT EXISTS(SELECT 1 FROM Resource  \
                  WHERE name = '{name}'  \
                  AND organization_number = '{org_number}'  LIMIT 1);"
        flag = self.pull(table)[0]
        #
        cols = ['email']
        values = [email]
        #
        if flag:
            for x, item in enumerate(values):
                if not item:
                    continue
                table = f'UPDATE Resource SET {cols[x]} = {item}\
                          WHERE name = {name} \
                          AND organization_number = {org_number} ;'
                self.push(table, query)
        else:
            self.push_resource(name=name,
                                organization=organization,
                                email=email)
    #
    def update_facility(self, name:str,
                        organization:str,
                        #asset_type:str|None = None,
                        #LAT:float|None = None,
                        #coordinates:list|None = None,
                        GCS:list|None = None,
                        description:str|None=None):
        """
        LAT : Water depth
        GCS : Geographic Coordinate System [latitude, longitude, description, units]
        coordinates : [x, y, z, system (global/local), reference, description]
        """
        # get region number:
        table = f"SELECT number from Organization WHERE name = '{organization}' ;"
        rows = self.pull(table)
        sub_number = rows[0]
        #
        table = f"SELECT EXISTS(SELECT 1 FROM Facility \
                  WHERE name = '{name}' \
                  AND organization_number = {sub_number}  LIMIT 1);"
        flag = self.pull(table)[0]
        #
        if flag:
            cols = ['description']
            values = [description]
            for x, item in enumerate(values):
                if not item:
                    continue
                table = f'UPDATE Facility SET {cols[x]} = {item}\
                          WHERE name = {name}\
                          AND organization_number = {sub_number};'
                self.push(table)
            #
            if GCS:
                self.update_GCS(number=flag, *GCS)
            # reference point
            #if coordinates:
            #    self.update_coordinates(number=coord_number, *coordinates)
        else:
            self.push_facility(name, organization, GCS, description)
    #
    def update_discipline(self, name: str, code: str,
                          description: str | None = None,
                          document: str | None = None):
        """"""
        document_number = None
        if document:
            1 / 0

        flag = self.if_exists(table='Discipline', tag='name', item=name)
        if flag:
            cols = ['code', 'description', 'document_number']
            values = [code, description, document_number]
            for item in [code, description, document]:
                if not item:
                    continue
                table = f'UPDATE Discipline SET {item} = {item}\
                          WHERE name = {name} ;'
                self.push(table)
        else:
            self.push_discipline(name=name, code=code,
                                 description=description,
                                 document=document)
    #
    def update_assembly(self, name: str,
                        facility: str, organization: str,
                        originator: str,
                        description: str | None = None,
                        coordinates: list | None = None,
                        size: list | None = None,
                        mass: list | None = None,
                        footprint: list | None = None,
                        documents: list | None = None,
                        date: str | None = None):
        """
        name: assembly id
        tag:
        facility: Facility id
        organization: Region id
        description: general Assembly information
        coordinates: [Northing (x), Easting (y), Elevation (z), system (global/local), reference, description]
        size: [length, width, height, orientation, description]
        mass: [mass_type, weight, cog[x, y, z] reference, date, description]
        documents: [reference documentation]
        """
        if not date:
            date = datetime.datetime.now().isoformat()

        table = f"SELECT Assembly.number, Facility.number \
                  FROM Assembly, Facility, Organization \
                  WHERE Assembly.asset_number = Facility.number\
                  AND Facility.subsidiary_number = Organization.number\
                  AND Assembly.name = '{name}' \
                  AND Organization.name = '{organization}' \
                  AND Facility.name = '{facility}';"

        flag = self.pull(table)
        # zone_number, asset_number
        # flag = self.if_exists(table='Assembly', tag='number', item=zone_number)
        #
        if flag:
            zone_number, asset_number = flag

            table = f'SELECT coord_number, size_number FROM Assembly \
                      WHERE number = {zone_number} ;'
            coord_number, size_number = self.pull(table)
            # main
            for item in [description]:
                if not item:
                    continue
                table = f'UPDATE Assembly SET {item} = {item}\
                          WHERE number = {zone_number} ;'
                self.push(table)
            # Assembly coordinates
            if any([coordinates, size, documents]):
                self.update_item(number=zone_number,
                                 coordinates=coordinates,
                                 size=size,
                                 documents=documents)
            # Assembly size
            # if size:
            #    self.update_itemsize(number=size_number, *size)
        else:
            self.push_assembly(name=name,
                               facility=facility,
                               organization=organization,
                               originator=originator,
                               description=description,
                               coordinates=coordinates,
                               size=size,
                               footprint=footprint,
                               documents=documents,
                               mass=mass,
                               date=date)
    #
    def update_item(self, name:str,
                    project: str,
                    assembly: str,
                    originator: str,
                    description:str|None=None,
                    discipline:str|None=None,
                    weight:list|None=None,
                    size:list|None=None,
                    footprint: list | None = None,
                    location: list | None = None,
                    documents:list|None=None,
                    date:str|None=None):
        """
        unit_weight : [weight, CoG, name, description, units]
        variable_weight : [weight, CoG, description, units]
        size : [length, width, height, orientation, description, units]
        """
        if not date:
            date = datetime.datetime.now().isoformat()
        #
        #flag = self.if_exists(table='Item', tag='name', item=name)
        #
        table = f"SELECT number FROM Project WHERE name = '{project}';"
        project_number = self.pull(table)[0]
        #
        table = f"SELECT number FROM Assembly WHERE name = '{assembly}';"
        assembly_number = self.pull(table)[0]
        #
        table = f"SELECT Item.number \
                  FROM Item \
                  WHERE Item.name = '{name}'\
                  AND Item.project_number = {project_number} \
                  AND Item.assembly_number = {assembly_number};"
        try:
            item_number = self.pull(table)[0]
        #
        #if item_number: # Update
            # get item number
            #table = f"SELECT number FROM Item WHERE name = '{name}';"
            #item_number = self.pull(table)[0]
            #
            # discipline
            #if not discipline: # Will be removed as discipline is not optional
            #    discipline_number = 0
            #else:
            #    table = f"SELECT number FROM Discipline WHERE name = '{discipline}';"
            #    discipline_number = self.pull(table)[0]
            #
            #project_number = None
            #if project:
            #    table = f"SELECT number FROM Project WHERE name = '{project}';"
            #    project_number = self.pull(table)[0]
            #
            #assembly_number = None
            #if assembly:
            #    table = f"SELECT number FROM Assembly WHERE name = '{assembly}';"
            #    assembly_number = self.pull(table)[0]
            #
            # main
            #cols = ['project_number', 'assembly_number', 'discipline_number',
            #        'timestamp', 'description', ]
            #values = [project_number, assembly_number, discipline_number,
            #          date, description]
            #for x, item in enumerate(values):
            #    if not item:
            #        continue
            #    if isinstance(item, str):
            #        table = f"UPDATE Item SET {cols[x]} = '{item}'\
            #                  WHERE name = '{name}' ;"
            #    else:
            #        table = f"UPDATE Item SET {cols[x]} = {item}\
            #                  WHERE name = '{name}' ;"
            #    self.push(table)
            #
            # Originator
            table = f"SELECT number FROM Resource WHERE name = '{originator}';"
            originator_number = self.pull(table)[0]
            #
            # item location
            if location:
                # TODO : get correct coord list
                self.push_item_coordinate(item_number, originator_number, date, location)
            # item size
            if size:
                self.push_item_dimension(item_number, originator_number, date, *size)
            # item footprint
            if footprint:
                self.push_item_footprint(item_number, originator_number, date, *footprint)
            #
            #  Weight
            if weight:
                self.push_item_mass(item_number, originator_number, date, *weight)
        except TypeError: # New
            #raise IOError(f"Item {name} not found")
            item_number = self.push_item(name=name,
                                         project=project,
                                         assembly=assembly,
                                         originator=originator,
                                         discipline=discipline,
                                         weight=weight,
                                         size=size,
                                         footprint=footprint,
                                         location=location,
                                         documents=documents,
                                         description=description,
                                         date=date)
        return item_number
    #
    #
    def update_item_mass(self, item_number:int,
                         originator_number: int,
                         date:str,
                         mass_type:str,
                         mass:float|None=None,
                         CoG:list|None=None):
        """
        [item_number, mass_type, mass, CoG, date, description]
        """
        table = f"SELECT EXISTS(SELECT 1 FROM ItemMass WHERE item_number = {item_number} \
                  AND mass_type = {mass_type}) AS flag;"
        flag = self.pull(table)[0]
        if flag:
            # update item size
            lastrowid = self.push_item_size()
    #
    def update_document(self, number:int, reference:str,
                        items:list):
        """
        """
        table =f"SELECT EXISTS(SELECT 1 FROM Document \
                 WHERE number = {number} \
                 AND name = {reference} LIMIT 1);"
        flag = self.pull(table)[0]
        if flag:
            1/0
        else:
            self._push_document(reference, items)
    #
    def update_coordinate(self, number:int,
                          coordinates:list|None=None,
                          system: str|None=None,
                          reference:str|None=None)->None:
        """

        :param number:
        :param coordinates: [x,y,z]
        :param system:
        :param reference:
        :return:
        """
        x, y, z = coordinates
        flag = self.if_exists(table='Coordinates', tag='number', item=number)
        values = [x, y, z, system, reference]
        cols = ['x', 'y', 'z', 'system', 'reference']
        if flag:
            for x, item in enumerate(values):
                if not item:
                    continue
                table = f'UPDATE Coordinates SET {cols[x]} = {item}\
                          WHERE number = {number} ;'
                self.push(table)
        else:
            self.push_coordinate(*values)
    #
    def update_GCS(self, number:int,
                    latitude:float, longitude:float,
                    reference:str|None=None,
                    units:str|None=None):
        """
        """
        flag = self.if_exists(table='GCS', tag='number', item=number)
        coordinates = [latitude, longitude,  reference, units]
        cols = ['latitude', 'longitude', 'reference', 'units']
        if flag:
            for x, item in enumerate(coordinates):
                if not item:
                    continue
                table = f'UPDATE Coordinates SET {cols[x]} = {item}\
                          WHERE number = {number} ;'
                self.push(table)
        else:
            self.push_coordinate(*coordinates)
#
# -----------------------------------
#
class WCDB_new(DB_table, DB_push):
    __slots__ = ['_url', '_db_name']

    def __init__(self, db_file: str|None=None,
                 url: str|None=None):
        """
        """
        super().__init__(db_file=db_file, url=url)
        self.new_tables()
    #
#
class WCDB_update(SQLdb, DB_update):
    __slots__ = ['_url', '_db_name']

    def __init__(self, db_file: str | None = None,
                     url: str | None = None):
        """
        """
        super().__init__(db_file=db_file, url=url)
#
# -----------------------------------
#
#def check_index(items:list, indices:list, value:list)->list:
#    """" """""
#    for x, idx in enumerate(indices):
#        try:
#            if not items[idx]:
#                items[idx] = value[x]
#        except IndexError:
#            items.append(value[x])
#    return items
#
# -----------------------------------
#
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
#
def get_shape_type(word_in:str):
    """
    """
    key = {"box": r"\b(box|cube|block|rectangle|cuboid)\b",
           "sphere": r"\b(sphere|ball|orb)\b",
           "cylinder": r"\b(cylinder|column|tub(ular|e))\b",}
    match = find_keyword(word_in, key)
    return match
#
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