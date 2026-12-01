from pathlib import Path
import numpy as np, pandas as pd, json
R=Path(__file__).resolve().parent
A=pd.read_csv(R/'philadelphia_tracts_DEMO_CALIBRATED.csv',dtype={'tract_geoid':str})
assert len(A)==408 and A.tract_geoid.nunique()==408
NS=pd.read_csv(R/'NSDUHsubstateExcelTab32-2023(1).csv',header=None,dtype=str)
line=NS[NS.astype(str).apply(lambda s:s.str.contains('Region 36 \\(Philadelphia\\)',regex=True)).any(axis=1)]
assert len(line)==1, 'Philadelphia AMI row not uniquely found'
ami=float(next(v for v in line.iloc[0].tolist() if isinstance(v,str) and v.endswith('%'))[:-1])/100
assert abs(ami-.2477)<1e-6
SM=pd.read_csv(R/'NSDUHsubstateExcelTab33-2023(1).csv',header=None,dtype=str)
smrow=SM[SM.astype(str).apply(lambda s:s.str.contains('Region 36 \\(Philadelphia\\)',regex=True)).any(axis=1)]
smi=float(next(v for v in smrow.iloc[0].tolist() if isinstance(v,str) and v.endswith('%'))[:-1])/100
ages=[('18-34','population_age_18_34'),('35-64','population_age_35_64'),('65+','population_age_65_plus')]
ins=['Medicaid','Medicare','Private/other','Uninsured']; trans=['Vehicle access','No household vehicle']
# Construct age-dependent mutually exclusive insurance allocation. Coverage from A is all-ages; applying to adult cohorts is a scenario approximation.
# Insurance shares by age are generated via positive multipliers, then normalized. Dual enrollment cannot be resolved from marginals.
ins_age_factors=np.array([[1.35,.18,1.05,1.45],[1.00,.55,1.12,1.05],[.55,6.50,.38,.25]])
rows=[]
for a in A.itertuples(index=False):
    for ai,(ag,field) in enumerate(ages):
        count=int(getattr(a,field));
        if count==0:continue
        medicaid=float(a.medicaid_rate); medicare=float(a.medicare_rate); uninsured=float(a.uninsured_rate)
        other=max(0.0,1-medicaid-medicare-uninsured)
        base=np.array([medicaid,medicare,other,uninsured]); prob=base*ins_age_factors[ai];prob/=prob.sum()
        # No vehicle is a HOUSEHOLD metric; using it as a person-level probability is explicitly an assumption.
        no_vehicle=float(a.households_no_vehicle_rate)
        t_adj=np.array([1.22,1.05,.80,1.15])
        no_vehicle_ins=np.clip(no_vehicle*t_adj,0.01,.92)
        # Recenter to make age-specific mean equal to tract household rate, approximately; bounded scalar scaling
        for _ in range(70):
            if float(prob@no_vehicle_ins)>no_vehicle:no_vehicle_ins*=.995
            else:no_vehicle_ins=np.minimum(.95,no_vehicle_ins*1.005)
        no_vehicle_ins=np.clip(no_vehicle_ins,.001,.95)
        for j,insurance in enumerate(ins):
            for ti,transport in enumerate(trans):
                pt=(1-no_vehicle_ins[j]) if ti==0 else no_vehicle_ins[j]
                rows.append(dict(cohort_id=f'{a.tract_geoid}_{ai+1:02d}_{j+1:02d}_{ti+1}',tract_geoid=a.tract_geoid,age_group=ag,insurance_type=insurance,transport_access=transport,population_weight=count*prob[j]*pt,origin_latitude=a.latitude,origin_longitude=a.longitude,tract_distress=float(a.frequent_mental_distress_pct),age_factor=[1.12,1.00,.72][ai],transport_factor=[1,1.06][ti]))
B=pd.DataFrame(rows)
# Adjust modeled need using age and synthetic distress proxy, then CALIBRATE adult-weighted prevalence to Philadelphia NSDUH AMI.
B['raw_need']=B.age_factor*np.clip(B.tract_distress/19,0.55,1.6)*B.transport_factor
W=B.population_weight.to_numpy();raw=B.raw_need.to_numpy()
lo,hi=0,2
for _ in range(100):
    mid=(lo+hi)/2; p=np.clip(raw*mid,.03,.65)
    if np.sum(W*p)/W.sum()<ami:lo=mid
    else:hi=mid
B['mental_health_need_rate']=np.clip(raw*(lo+hi)/2,.03,.65)
# 30% care-seeking conditional on modeled need: demonstration assumption; no claimed measured local utilization.
B['care_seeking_rate']=.30
B['estimated_demand']=B.population_weight*B.mental_health_need_rate*B.care_seeking_rate
B['expected_visits_per_patient']=6.0
B['estimated_annual_visits']=B.estimated_demand*B.expected_visits_per_patient
B['scenario_id']='baseline_30pct_6visits'
B['need_definition']='NSDUH_any_mental_illness_past_year'
B['demand_period']='annual'
B['coordinates_are_synthetic']=True
B['insurance_and_vehicle_are_modeled']=True
B['source_version']='Dataset A calibrated demo v2 + NSDUH 2021-2023 Philadelphia Region 36; Dataset B v1'
cols=['cohort_id','tract_geoid','age_group','insurance_type','transport_access','population_weight','mental_health_need_rate','care_seeking_rate','estimated_demand','origin_latitude','origin_longitude','scenario_id','expected_visits_per_patient','estimated_annual_visits','need_definition','demand_period','coordinates_are_synthetic','insurance_and_vehicle_are_modeled','source_version']
B=B[cols]
for c in ['population_weight','mental_health_need_rate','estimated_demand','estimated_annual_visits'] :B[c]=B[c].round(9)
B.to_csv(R/'synthetic_cohorts.csv',index=False)
# checks
adult=A.population_adult.sum(); cohort_pop=B.population_weight.sum();assert abs(adult-cohort_pop)<1e-4
check=B.groupby('tract_geoid').population_weight.sum().reindex(A.tract_geoid,fill_value=0).to_numpy();assert np.allclose(check,A.population_adult,atol=1e-5)
for ag,field in ages:
    x=B[B.age_group==ag].groupby('tract_geoid').population_weight.sum().reindex(A.tract_geoid,fill_value=0).to_numpy()
    assert np.allclose(x,A[field],atol=1e-5)
weighted_need=(B.population_weight*B.mental_health_need_rate).sum()/adult
assert abs(weighted_need-ami)<1e-7
assert B.cohort_id.is_unique and B.estimated_demand.ge(0).all()
summary={'tracts':len(A),'zero_adult_tracts':int((A.population_adult==0).sum()),'cohort_rows':len(B),'adult_population':int(adult),'sum_cohort_weights':float(cohort_pop),'NSDUH_2021_2023_Philadelphia_AMI_rate':ami,'NSDUH_2021_2023_Philadelphia_SMI_rate_context_only':smi,'cohort_weighted_need_rate':float(weighted_need),'care_seeking_rate_scenario':.3,'expected_patients_seeking_care_annual':float(B.estimated_demand.sum()),'visits_per_patient_assumption':6,'expected_annual_visits':float(B.estimated_annual_visits.sum()),'source_dataset_A':'philadelphia_tracts_DEMO_CALIBRATED.csv','coordinate_status':'artificial demonstration grid; not real tract points','insurance_status':'mutually exclusive synthetic groups; adult rates not independently calibrated to actual insurance marginals; no dual category','vehicle_status':'household no-vehicle rate used as proxy for person access','precision':'fractional expected counts, not individuals'}
(R/'dataset_b_validation.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(summary,indent=2))
