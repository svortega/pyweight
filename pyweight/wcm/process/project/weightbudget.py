# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
from dataclasses import dataclass
import datetime

# package imports
from pyweight.database.utils.db_utils import MapGeneralSQL
from pyweight.utils.textio.main import find_keyword


@dataclass
class WeightBudgetItem:
    number: int
    name: str
    project: str | int  # to be updated
    mass: list
    # allowance:float
    document: list | None
    #timestamp: str
    description: str | None = None
#
#
class WeightBudget(MapGeneralSQL):
    __slots__ = ['_url', '_project_number']

    def __init__(self, project_number: int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number

    #
    # ---------------------------------
    #
    def _pull_local(self, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM  ProjectWeightBudget \
                  WHERE project_number  = {self._project_number};"
        return self.pull(table, fetchall=True)
    #
    # ---------------------------------
    #
    #def _pull_budget(self, number: int, item: str = '*',
    #                 fetchall: bool = False):
    #    """ """
    #    table = f"SELECT {item} FROM  ProjectWeightBudget \
    #              WHERE project_number  = {self._project_number} \
    #              AND number={number}; "
    #    return self.pull(table, fetchall=fetchall)
    #
    #
    def _pull_items(self, number: int, item: str = '*'):
        """ """
        table = f"SELECT {item} FROM  ProjectWeightBudgetItem \
                  WHERE weight_budget_number  = {number}; "
        data = self.pull(table, fetchall=True)
        newdata = []
        for item in data:
            newdata.append(list(item[2:]))
            if item[5]:
                staff = self._pull_org_staff(number=item[5])
                newdata[-1][3] = staff[1]
        return newdata

    #
    #def _pull_project(self, number: int, item: str = '*'):
    #    """ """
    #    table = f"SELECT {item} FROM  Project \
    #              WHERE number  = {number}; "
    #    return self.pull(table, fetchall=False)
    #
    #
    # ---------------------------------
    #
    def __getitem__(self, name: str):
        """
        """
        try:
            idx = self._labels.index(name)
            number = self._items[idx]
        except ValueError:
            raise IOError(f' Item: {name} not valid')
        #
        table = f"SELECT ProjectWeightBudget.number, ProjectWeightBudget.name,\
                    Project.name, ProjectWeightBudget.description, ProjectWeightBudget.document_number\
                    FROM ProjectWeightBudget\
                    INNER JOIN Project ON Project.number = ProjectWeightBudget.project_number\
                    AND ProjectWeightBudget.number = {number}\
                    AND project.number  = {self._project_number};"
        data = self.pull(table, fetchall=False)
        #
        #data = self._pull_budget(number)
        items = self._pull_items(data[0])
        #project = self._pull_project(number=data[2])
        #
        document = None
        if data[4]:
            document = self._pull_document(number=data[4])
        #
        # 1 / 0
        return WeightBudgetItem(number=data[0],
                                name=data[1],
                                project=data[2],
                                mass=items,
                                document=document,
                                #timestamp=data[-2],
                                description=data[3])
    #
    # ---------------------------------
    #
    @staticmethod
    def _budget_keywords(word_in: str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "mass": r"\b(mass|weight)\b",
               # "predicted": r"\b(predicted)\b",
               # "nte": r"\b(n(ot)(_|-|\s*)?t(o)?(_|-|\s*)?e(xceed)?)\b",
               "allowance": r"\b(allowance)\b",
               "description": r"\b(description)\b",
               "documents": r"\b(d(ocument(s)?)?|drawing(s)?|background)\b",
               "timestamp": r"\b(timestamp|date)\b",
               "originator": r"\b(originator(s)?|user|staff|owner)\b", }
        match = find_keyword(word_in, key)
        return match
#
# ----------------------------------
#
#
class WeightBudgetGlobal(WeightBudget):
    __slots__ = ['_url', '_project_number']

    def __init__(self, project_number: int,
                 url: str):
        """
        """
        super().__init__(project_number, url=url)
        #self._project_number = project_number
    #
    # ---------------------------------
    #
    def _item_push(self, name: str, values: dict | list | tuple) -> int | list:
        """ """
        date = datetime.datetime.now().isoformat()
        # originator_number = None
        newval = {'name': name, 'originator_number': None,
                  'project_number': self._project_number,
                  'timestamp': date, 'description': None,
                  'document_number': None, }
        #
        for key, item in values.items():
            try:
                keyword = self._budget_keywords(key)
            except OSError:
                continue
            match keyword:
                case 'name':
                    newval['name'] = item
                case 'allowance':
                    newval['allowance'] = item
                case 'description':
                    newval['description'] = item
                case 'originator':
                    newval['originator_number'] = item.number
        #
        for key, item in values.items():
            try:
                keyword = self._budget_keywords(key)
            except OSError:
                continue
            match keyword:
                case 'documents':
                    number = self.push_document(name=name,
                                                originator_number=newval['originator_number'],
                                                items=item)
                    newval['document_number'] = number
                case 'mass':
                    if isinstance(item, dict):
                        number, mass_type = self.push_mass(item)
                        newval['mass_type'] = mass_type
                        newval['mass_number'] = number
                    elif isinstance(item[0], str):
                        number, mass_type = self.push_mass(item)
                        newval['mass_type'] = mass_type
                        newval['mass_number'] = number
                    elif isinstance(item, list | tuple):
                        newval['mass_type'] = []
                        newval['mass_number'] = []
                        for step in item:
                            number, mass_type = self.push_mass(step)
                            newval['mass_type'].append(mass_type)
                            newval['mass_number'].append(number)
                    else:
                        raise IOError(' input data not valid')
        #
        cols = ['name', 'project_number', 'originator_number', 
                'document_number', 'description', 'timestamp']
        colvalues = [newval['name'], newval['project_number'],
                     newval['originator_number'] , 
                     newval['description'], newval['document_number'],
                     newval['timestamp']]
        budget_number = self._push_data(table='ProjectWeightBudget',
                                        cols=cols, values=colvalues)
        #
        cols = ['weight_budget_number',
                'originator_number', 'timestamp',
                'mass_type', 'mass_number', 'allowance']
        colvalues = [budget_number,
                     newval['originator_number'], date]

        if isinstance(newval['mass_type'], str):
            colvalues.extend([newval['mass_type'], newval['mass_number'], newval['allowance']])
            self._push_data(table='ProjectWeightBudgetItem',
                            cols=cols, values=colvalues)
        elif isinstance(newval['mass_type'], list | tuple):
            steps = len(newval['mass_type'])
            if isinstance(newval['allowance'], int | float):
                newval['allowance'] = [newval['allowance']] * steps
            #
            for idx in range(steps):
                stepvalues = colvalues.copy()
                stepvalues.extend([newval['mass_type'][idx], newval['mass_number'][idx],
                                   newval['allowance'][idx]])
                self._push_data(table='ProjectWeightBudgetItem',
                                cols=cols,
                                values=stepvalues)
        else:
            raise IOError('mass not valid')
        #
        # cols = list(newval.keys())
        # colvalues = list(newval.values())
        # budget_number = self._push_data(table='ProjectWeightBudget', cols=cols, values=colvalues)
        return budget_number
    #
    # ---------------------------------
    #
    def __setitem__(self, name: int | str,
                    values: tuple | list | dict | int | str) -> None:
        """
        """
        try:
            idx = self._labels.index(name)
            raise IOError(f"Item {name} already exist")
        except:
            self._item_push(name=name, values=values)
    #
    # ---------------------------------
    #
#