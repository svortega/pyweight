# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
from dataclasses import dataclass
import datetime

# package imports
from pyweight.utils.sqlwrap.main import GeneralSQL
from pyweight.utils.textio.main import find_keyword


@dataclass
class PhaseItem:
    number: int
    name :str
    project :str |int # to be updated
    stage :int
    factor :float
    timestamp :str
    description :str |None =None
#
class Phase(GeneralSQL):
    __slots__ = ['_url', '_project_number']

    def __init__(self, project_number :int,
                 url: str):
        """
        """
        super().__init__(url=url)
        self._project_number = project_number
    #
    # ---------------------------------
    #
    def _pull_local(self, item :str = '*'):
        """ """
        table = f"SELECT {item} FROM  ProjectPhase \
                  WHERE project_number  = {self._project_number};"
        return self.pull(table, fetchall=True)
    #
    def _pull_phase(self, number :int, item :str = '*'):
        """ """
        table = f"SELECT {item} FROM  ProjectPhase \
                  WHERE project_number  = {self._project_number} \
                  AND number={number}; "
        return self.pull(table, fetchall=False)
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
            raise IOError(f' Phase: {name} not valid')
        #
        data = self._pull_phase(number)
        return PhaseItem(number=data[0],
                         name=data[1],
                         project=data[2],
                         stage=data[3],
                         factor=data[4],
                         timestamp=data[-2],
                         description=data[-1])

    #
    # -----------------------------------
    #
    def _get_df(self):
        """ """
        data = self._pull_local()
        newdata = []
        for item in data:
            project = self._pull_data(query='Project',
                                      number=item[2],
                                      timestamp=False)
            newdata.append([*item[:2], project[1], *item[3:]])
        #
        cols = ['number', 'name', 'project',
                'stage', 'factor', 'document', 'description']
        return self.db.DataFrame(newdata, columns=cols)
    #
    # -----------------------------------
    #
    @staticmethod
    def _phase_keywords(word_in: str):
        """
        """
        key = {"name": r"\b(name|id)\b",
               "stage": r"\b(stage(_|-|\s*)?rank(ing)?)\b",
               "factor": r"\b(factor)\b",
               "status": r"\b(status)\b",
               "description": r"\b(description)\b",
               "originator": r"\b(originator(s)?|user|staff|owner)\b",
               "timestamp": r"\b(timestamp)\b",}
        match = find_keyword(word_in, key)
        return match
    #
    @staticmethod
    def _flag_keywords(word_in: str) -> int:
        """
        """
        key = {"installed": r"\b(install(ed)?|commission(ed)?)\b",
               "uninstalled": r"\b(uninstalled|decommission(ed)?|removed)\b", }
        match = find_keyword(word_in, key)
        # if match in ["installed"]:
        #    return 1
        # else:
        #    return 0
        return match
#
# ----------------------------------
#
class PhaseGlobal(Phase):
    __slots__ = ['_url', '_project_number']

    def __init__(self, project_number :int,
                 url: str):
        """
        """
        super().__init__(project_number, url=url)
    #
    # ---------------------------------
    #
    def _item_push(self, name: str, values: dict |list |tuple):
        """ """
        date = datetime.datetime.now().isoformat()
        originator_number = None
        newval= {'name': name,
                 'project_number': self._project_number,
                 'factor': 1.0, 'flag_installed': 0,
                 'timestamp': date,}
        #
        if isinstance(values, list |tuple):
            # [description, stage_ranking, factor, ]
            # TODO : docs
            flag = 'uninstalled'
            if isinstance(values[-1], str):
                try:
                    flag = self._flag_keywords(values[-1])
                    values.pop()
                except IOError:
                    pass
            try:
                factor = values[2]
            except IndexError:
                factor = 1.0
            values ={'description': values[0],
                      'stage_ranking': values[1],
                      'factor': factor,
                      'status': flag}
        #
        for key, item in values.items():
            try:
                keyword = self._phase_keywords(key)
            except OSError:
                continue
            match keyword:
                case 'description':
                    newval['description'] = item
                case 'stage':
                    newval['stage_ranking'] = item
                case 'factor':
                    newval['factor'] = item
                case 'timestamp':
                    newval['timestamp'] = item                
                case 'status':
                    status = self._flag_keywords(item)
                    flag = 0
                    if status in ["installed"]:
                        flag = 1
                    # else:
                    #    flag = 0
                    newval['flag_installed'] = flag
                case 'originator':
                    originator_number = item.number
                    newval['originator_number'] = item.number
        #
        for key, item in values.items():
            try:
                keyword = self._phase_keywords(key)
            except OSError:
                continue
            match keyword:
                case 'documents':
                    # push document items
                    number = self.push_document(name=name,
                                                originator_number=originator_number,
                                                items=item)
                    newval['document_number'] = number
        #
        cols = list(newval.keys())
        colvalues = list(newval.values())
        self._push_data(table='ProjectPhase', cols=cols, values=colvalues)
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
    # -----------------------------------
    #
#