# Copyright (c) 2020 pyweight
#
# Python stdlib imports
from __future__ import annotations
#import datetime
#import os
from typing import NamedTuple
#from dataclasses import dataclass

# package imports
#from pyweight.utils.sqlwrap.main import GeneralSQL, SQLdb
#from pyweight.process.organization import Organization
#from pyweight.process.project import ProjectGlobal
from pyweight.utils.dfwrap.main import DBframework
import matplotlib.pyplot as plt
#
#
#
class SummaryOutput(NamedTuple):
    """ """
    nw_df: DBframework
    db: DBframework = DBframework()
    #
    @property
    def df(self):
        """ """
        return self.nw_df.to_native()
    #
    # ---------------------------------
    #
    @property
    def unit(self):
        """ """
        1/0
    #
    @property
    def zone(self):
        """ """
        grp_name = ['group', 'asset', 'zone', 'zone_number', 'mass_type']
        #
        #group1 = self._df.with_columns([self.db.col('gross').alias('weight'),
        #                               (self.db.col('GWxLCG').alias('LCG')),
        #                               (self.db.col('GWxTCG').alias('TCG')),
        #                               (self.db.col('GWxVCG').alias('VCG'))]
        #                               ).group_by(grp_name).agg([self.db.col('weight').sum(),
        #                                                         self.db.col('LCG').sum() / self.db.col('gross').sum(),
        #                                                         self.db.col('TCG').sum() / self.db.col('gross').sum(),
        #                                                         self.db.col('VCG').sum() / self.db.col('gross').sum()])
        #
        #group1 = self._df.with_columns([self.db.col('gross').sum().alias('weight'),
        #                               (self.db.col('GWxLCG').sum() / self.db.col('gross').sum()).alias('LCG'),
        #                               (self.db.col('GWxTCG').sum() / self.db.col('gross').sum()).alias('TCG'),
        #                               (self.db.col('GWxVCG').sum() / self.db.col('gross').sum()).alias('VCG')]
        #                               ).group_by(grp_name).agg([self.db.col('weight'),
        #                                                         self.db.col('LCG'),
        #                                                         self.db.col('TCG'),
        #                                                         self.db.col('VCG')])
        #
        #test1 = group1.to_pandas()
        #
        group = self.nw_df.group_by(grp_name).agg(
                                                weight = self.db.col('gross').sum(),
                                                LCG = self.db.col('GWxLCG').sum() / self.db.col('gross').sum(),
                                                TCG = self.db.col('GWxTCG').sum() / self.db.col('gross').sum(),
                                                VCG = self.db.col('GWxVCG').sum() / self.db.col('gross').sum(),
                                               ).sort('zone_number')
        #
        #test = group.to_pandas()
        #group = group.drop('zone_number')
        return ZoneResultOut(df=group)
    #
    # ---------------------------------
    #
    @property
    def discipline(self):
        """ """
        group = self._df.group_by(['group', 'asset', 'zone', 'mass_type','discipline']).agg(
            weight = self.db.col('gross').sum(),
            LCG = self.db.col('GWxLCG').sum() / self.db.col('gross').sum(),
            TCG = self.db.col('GWxTCG').sum() / self.db.col('gross').sum(),
            VCG = self.db.col('GWxVCG').sum() / self.db.col('gross').sum(),
        )
        #
        test = group.to_pandas()
        #
        1 / 0
#
class ResultOut:
    __slots__ = ['nw_df', 'db', '_mass_type']

    def __init__(self, df):
        """
        """
        self.nw_df: DBframework  = df
        self._mass_type:list = df.get_column('mass_type').unique().to_list()
        self.db: DBframework = DBframework()
    #
    #@property
    #def df(self):
    #    """ """
    #    return self._df.to_native()
    #
    def __getattribute__(self, attr):
        """ """
        try:
            return super().__getattribute__(attr)
        except AttributeError:
            if attr in self._mass_type:
                #print(f'mass type : {attr}')
                group = self.nw_df.filter(self.db.col('mass_type') == attr)
                #group2 = self._df.filter(self._df['mass_type']=='dry')
            else:
                raise AttributeError
        #
        return GeneralOutput(group)
    #
    # -----------------------------------
    #
    #def __str__(self) -> str:
    #    """ """
    #    df = self.nw_df.drop('zone_number')
    #    table = self.db.tabulate(df)
    #    return table
#
#
class ZoneResultOut(ResultOut):
    __slots__ = ['nw_df', 'db', '_mass_type']

    def __init__(self, df):
        """
        """
        super().__init__(df=df)
    #
    # -----------------------------------
    #
    def _df(self):
        """ """
        grp_name = ['group', 'asset', 'zone', 'zone_number']
        df = self.nw_df.group_by(grp_name).agg(
            weight = self.db.col('weight').sum(),
            LCG = (self.db.col('weight')*self.db.col('LCG')).sum() / self.db.col('weight').sum(),
            TCG = (self.db.col('weight')*self.db.col('TCG')).sum() / self.db.col('weight').sum(),
            VCG = (self.db.col('weight')*self.db.col('VCG')).sum() / self.db.col('weight').sum(),
            ).sort('zone_number')
        #
        df = df.drop('zone_number')
        return df
    #
    @property
    def df(self):
        """ """
        #grp_name = ['group', 'asset', 'zone', 'zone_number']
        #df = self.nw_df.group_by(grp_name).agg(
        #    weight = self.db.col('weight').sum(),
        #    LCG = (self.db.col('weight')*self.db.col('LCG')).sum() / self.db.col('weight').sum(),
        #    TCG = (self.db.col('weight')*self.db.col('TCG')).sum() / self.db.col('weight').sum(),
        #    VCG = (self.db.col('weight')*self.db.col('VCG')).sum() / self.db.col('weight').sum(),
        #    ).sort('zone_number')
        #
        #df = df.drop('zone_number')
        return self._df().to_native()
    #
    # -----------------------------------
    #
    def __str__(self) -> str:
        """ """
        table = self.db.tabulate(self._df())
        return table
    #
    # -----------------------------------
    #
    def plot(self, chart: str = 'bar'):
        """ """
        df = self._df()
        labels = df.get_column('zone').to_list()
        data = df.get_column('weight').to_numpy() / 1.0e6
        #
        if chart in ['bar']:
            plt.xticks(range(len(data)), labels)
            plt.xlabel('Zone')
            plt.ylabel('Weight [t]')
            plt.title('Summary')
            plt.bar(range(len(data)), data)
            plt.grid(color='#95a5a6', linestyle='--',
                     linewidth=1, axis='y', alpha=0.7)
        elif chart in ['pie']:
            fig, ax = plt.subplots()
            ax.pie(data, labels=labels)            
            #1 / 0
        else:
            raise NotImplementedError
        #
        plt.show()
        #1/0
#
