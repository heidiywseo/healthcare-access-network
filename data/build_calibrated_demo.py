import numpy as np,pandas as pd
from pathlib import Path
R=Path('/mnt/data'); d=pd.read_csv(R/'philadelphia_tracts_VERIFIED_PARTIAL.csv',dtype={'tract_geoid':str}); old=pd.read_csv(R/'philadelphia_tracts_DEMO.csv',dtype={'tract_geoid':str}); n=len(d)
county=pd.read_csv(R/'Vital_Population_Cty(1).csv'); a=county[(county.year==2024)&(county.sex=='All sexes')&(county.race_ethnicity=='All races/ethnicities')].set_index('age_category')['count_']; total=a['All ages']; age18=(2/5)*a['15-19']+sum(a[x] for x in ['20-24','25-29','30-34']); age35=sum(a[x] for x in ['35-39','40-44','45-49','50-54','55-59','60-64']); age65=a['65+']; child=total-age18-age35-age65
p=d.population_total.to_numpy(dtype=int); active=p>0; w=p.astype(float); w=w/w.sum(); seed=np.array([int(x[-6:]) for x in d.tract_geoid]); rng=np.random.default_rng(20261110)
# no race-driven socioeconomic model: stable seeded, weak spatial-agnostic variation for illustrative scenarios
z=rng.normal(0,1,n); z=np.clip(z,-2.3,2.3)
def calibrate(raw,target,weight=w,lo=.001,hi=.98):
    raw=np.asarray(raw,dtype=float); L=-2.;H=2.
    for _ in range(100):
        m=(L+H)/2; v=np.clip(raw+m,lo,hi); avg=np.sum(weight*v)
        if avg<target:L=m
        else:H=m
    return np.clip(raw+(L+H)/2,lo,hi)
# Age marginals anchored to observed county counts. 18-19 is 2/5 of 15-19 group (explicit uniform-age approximation).
fr=np.array([child,age18,age35,age65],dtype=float)/total
raw=np.column_stack([fr[0]*np.exp(rng.normal(0,.12,n)),fr[1]*np.exp(rng.normal(0,.16,n)),fr[2]*np.exp(rng.normal(0,.10,n)),fr[3]*np.exp(rng.normal(0,.17,n))]); raw/=raw.sum(axis=1)[:,None]
# IPF to preserve citywide age shares (in population-weighted sense)
for _ in range(200):
    raw*=fr/np.sum(w[:,None]*raw,axis=0);raw/=raw.sum(axis=1)[:,None]
counts=np.floor(p[:,None]*raw).astype(int);rem=p-counts.sum(axis=1)
for i in range(n):
    if rem[i]:
        for j in np.argsort(-(p[i]*raw[i]-counts[i]))[:rem[i]]:counts[i,j]+=1
d['population_adult']=counts[:,1:].sum(axis=1);d['population_age_18_34']=counts[:,1];d['population_age_35_64']=counts[:,2];d['population_age_65_plus']=counts[:,3]
# Rates calibrated to external city benchmarks; varying tracts are scenario variation, not observed relationships
poverty=calibrate(.214+.095*z,.214,lo=.025,hi=.65)
medicaid=calibrate(.283+.11*z,.283,lo=.04,hi=.75)
uninsured=calibrate(.0711+.025*z+rng.normal(0,.012,n),.0711,lo=.008,hi=.25)
no_vehicle=calibrate(.2791+.105*z+rng.normal(0,.025,n),.2791,lo=.025,hi=.8)
transit=calibrate(.20+.075*z+rng.normal(0,.025,n),.20,lo=.02,hi=.7)
# Medicare adult-age dependence + modest synthetic variation; calibrated on total population (benchmark Data USA denominator)
senior=np.divide(d.population_age_65_plus,p,out=np.zeros(n),where=p>0)
medicare=calibrate(.0964+0.42*(senior-np.sum(w*senior))+rng.normal(0,.012,n),.0964,lo=.015,hi=.35)
# income: city median cannot be reconstructed from tract medians; use a scenario location parameter anchored to 61953
income=np.round(61953*np.exp(-.36*z)/100)*100
# center weighted median of modeled tract medians at 61953 (NOT true city household median)
ix=np.argsort(income); median=income[ix][np.searchsorted(np.cumsum(w[ix]),.5)]; income=np.round(income*61953/median/100)*100
# Mental distress: source says 'nearly one in five', choose 19% explicit scenario reference, not exact published point estimate
adult_w=d.population_adult.to_numpy(dtype=float); adult_w=adult_w/adult_w.sum(); distress=calibrate(.19+.035*z+rng.normal(0,.012,n),.19,weight=adult_w,lo=.08,hi=.34)
for col,v in [('poverty_rate',poverty),('medicaid_rate',medicaid),('uninsured_rate',uninsured),('households_no_vehicle_rate',no_vehicle),('transit_commute_share',transit),('medicare_rate',medicare)]:d[col]=np.where(active,np.round(v,6),np.nan)
d['median_household_income']=np.where(active,income,np.nan);d['frequent_mental_distress_pct']=np.where(active,np.round(100*distress,4),np.nan)
# Preserve fake coords explicitly for code compatibility, not for real routing
coords=old.set_index('tract_geoid')[['latitude','longitude']];d[['latitude','longitude']]=d['tract_geoid'].map(coords['latitude']).to_frame().assign(longitude=d['tract_geoid'].map(coords['longitude'])).to_numpy()
d['data_year']=2024;d['source_version']='2024 uploaded tract estimates + county age + published 2024 city benchmark calibration; DEMO v2';d['is_synthetic_demo']=True;d['coordinates_are_synthetic']=True;d['estimated_fields_method']='Observed citywide benchmarks; simulated tract variation; calibrated weighted means; not observed tract data';d['socioeconomic_fields_are_modeled']=True;d['income_is_synthetic_tract_median']=True;d['mental_distress_is_synthetic_proxy']=True
assert len(d)==408 and d.tract_geoid.nunique()==408 and d.population_total.sum()==1579706
assert (d.population_age_18_34+d.population_age_35_64+d.population_age_65_plus==d.population_adult).all()
assert (d.population_adult<=d.population_total).all()
assert np.isfinite(d.loc[active,['poverty_rate','medicaid_rate','uninsured_rate','households_no_vehicle_rate','transit_commute_share','medicare_rate','frequent_mental_distress_pct']]).all().all()
out=R/'philadelphia_tracts_DEMO_CALIBRATED.csv';d.to_csv(out,index=False)
for c in ['poverty_rate','medicaid_rate','uninsured_rate','households_no_vehicle_rate','transit_commute_share','medicare_rate']:
 print(c,round(np.sum(w*d[c].fillna(0)),5))
print('adult',int(d.population_adult.sum()),'distress',round(np.sum(adult_w*d.frequent_mental_distress_pct.fillna(0)),3),'income weighted median',median,'rows',len(d),'cols',len(d.columns))
