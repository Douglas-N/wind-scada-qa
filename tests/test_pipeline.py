import pandas as pd
from pipeline import flag_data, coverage


def test_flags_and_coverage():
    raw=pd.DataFrame({'Wind_turbine_name':['T1']*5,'Date_time':['2014-01-01T01:00:00+01:00','2014-01-01T01:10:00+01:00','2014-01-01T01:10:00+01:00','2014-01-01T01:30:00+01:00','2014-01-01T01:40:00+01:00'],'Ws_avg':[7,8,8,-1,9],'P_avg':[600,700,700,100,-5]})
    d=flag_data(raw)
    assert d.duplicate_key.sum()==2
    assert d.negative_wind.sum()==1
    assert d.negative_power_review.sum()==1
    assert d.eligible_for_eda.sum()==2
    assert str(d.timestamp.iloc[0])=='2014-01-01 00:00:00+00:00'
    assert coverage(d).missing_slots.iloc[0]==1


def test_missing_values():
    raw=pd.DataFrame({'Wind_turbine_name':['T1'],'Date_time':['bad'],'Ws_avg':[None],'P_avg':[50]})
    d=flag_data(raw)
    assert not d.eligible_for_eda.iloc[0]
    assert d.missing_measurement.iloc[0]
