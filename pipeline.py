"""Preliminary SCADA data quality and exploratory analysis (ENGIE schema)."""
import argparse
from pathlib import Path
import hashlib
import json
import time
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

COLS = {'Wind_turbine_name':'turbine_id','Date_time':'timestamp','Ws_avg':'wind_speed_ms','P_avg':'power_kw'}


def flag_data(raw):
    missing = set(COLS) - set(raw.columns)
    if missing:
        raise ValueError(f'Missing source columns: {sorted(missing)}')
    d = raw[list(COLS)].rename(columns=COLS).copy()
    d['source_row'] = np.arange(len(d))
    d['timestamp'] = pd.to_datetime(d['timestamp'], utc=True, errors='coerce')
    for col in ['wind_speed_ms','power_kw']:
        d[col] = pd.to_numeric(d[col], errors='coerce')
    d['missing_key'] = d['turbine_id'].isna() | d['timestamp'].isna()
    d['missing_measurement'] = ~np.isfinite(d['wind_speed_ms']) | ~np.isfinite(d['power_kw'])
    d['duplicate_key'] = d.duplicated(['turbine_id','timestamp'], keep=False) & ~d['missing_key']
    d['negative_wind'] = d['wind_speed_ms'] < 0
    d['off_grid'] = d['timestamp'].notna() & (d['timestamp'] != d['timestamp'].dt.floor('10min'))
    # Negative power may be legitimate auxiliary consumption; flag, do not remove.
    d['negative_power_review'] = d['power_kw'] < 0
    hard = ['missing_key','missing_measurement','duplicate_key','negative_wind','off_grid']
    d['eligible_for_eda'] = ~d[hard].any(axis=1)
    return d


def coverage(d):
    records = []
    keyed = d.loc[~d['missing_key'] & ~d['off_grid']]
    for turbine, g in keyed.groupby('turbine_id'):
        ts = g['timestamp'].drop_duplicates().sort_values()
        expected = int((ts.iloc[-1]-ts.iloc[0])/pd.Timedelta(minutes=10))+1
        records.append(dict(turbine_id=turbine, start_utc=ts.iloc[0], end_utc=ts.iloc[-1], expected_slots=expected,
                            observed_slots=len(ts), missing_slots=expected-len(ts), coverage_pct=100*len(ts)/expected))
    return pd.DataFrame(records, columns=['turbine_id','start_utc','end_utc','expected_slots','observed_slots','missing_slots','coverage_pct'])


def run(input_path, output_dir):
    start = time.perf_counter()
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    d = flag_data(pd.read_csv(input_path, usecols=lambda c: c in COLS))
    clean = d[d.eligible_for_eda].copy()
    flags = ['missing_key','missing_measurement','duplicate_key','negative_wind','off_grid','negative_power_review']
    summary = pd.DataFrame({'check':flags,'flagged_rows':[int(d[c].sum()) for c in flags]})
    summary['percent_of_input'] = 100*summary.flagged_rows/max(len(d),1)
    summary.to_csv(out/'quality_report.csv', index=False)
    d.to_csv(out/'flagged_records.csv', index=False)
    coverage(d).to_csv(out/'coverage_by_turbine.csv', index=False)
    if clean.empty:
        raise ValueError('No eligible records. See quality_report.csv.')
    clean.groupby('turbine_id')[['wind_speed_ms','power_kw']].agg(['count','mean','std','min','max']).to_csv(out/'descriptive_statistics.csv')
    clean['wind_bin_ms'] = np.floor(clean['wind_speed_ms']*2)/2 + .25
    binned = clean.groupby(['turbine_id','wind_bin_ms'])['power_kw'].agg(['count','mean','std']).reset_index()
    binned.to_csv(out/'power_curve_bins.csv', index=False)
    fig,ax=plt.subplots(figsize=(8,5))
    for turbine,g in clean.groupby('turbine_id'):
        ax.scatter(g.wind_speed_ms,g.power_kw,s=3,alpha=.12,label=str(turbine),rasterized=True)
        b=binned[(binned.turbine_id==turbine)&(binned['count']>=10)]
        ax.plot(b.wind_bin_ms,b['mean'],linewidth=1.5)
    ax.set(xlabel='Wind speed (m/s)',ylabel='Active power (kW)',title='Observed SCADA power curves (exploratory)'); ax.legend(markerscale=3); fig.tight_layout(); fig.savefig(out/'power_curve.png',dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,5));
    for turbine,g in clean.groupby('turbine_id'):
        ax.hist(g.wind_speed_ms,bins=30,density=True,histtype='step',label=str(turbine))
    ax.set(xlabel='Wind speed (m/s)',ylabel='Density',title='Wind speed distribution'); ax.legend(); fig.tight_layout(); fig.savefig(out/'wind_distribution.png',dpi=150); plt.close(fig)
    meta={'input_file':Path(input_path).name,'input_sha256':hashlib.file_digest(open(input_path,'rb'),'sha256').hexdigest() if hasattr(hashlib,'file_digest') else hashlib.sha256(Path(input_path).read_bytes()).hexdigest(),'input_rows':len(d),'eligible_rows':len(clean),'excluded_rows':len(d)-len(clean),'runtime_seconds':round(time.perf_counter()-start,3),'pandas_version':pd.__version__,'numpy_version':np.__version__,'matplotlib_version':matplotlib.__version__}
    (out/'run_summary.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps(meta,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',required=True); p.add_argument('--output',default='outputs')
    a=p.parse_args(); run(a.input,a.output)
