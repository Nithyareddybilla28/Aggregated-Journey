import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import timedelta
df=pd.read_excel('cja_data.xlsx')
# grouping people with same person id and considering duration of journey with least time to maximum time
df.to_csv("cja.csv",index=False)
def aggregate_user_journey(df: pd.DataFrame) -> pd.DataFrame:
    df['Minute']=pd.to_datetime(df['Minute'],errors='coerce')
    metric_cols=['Events [US SMB Orders Exist (Person)]',
                 'Visitor Registration (e28) [US SMB Orders Exist (Person)]',
                 'Page Views [US SMB Orders Exist (Person)]','Product Views [US SMB Orders Exist (Person)]',
                 'Cart Additions [US SMB Orders Exist (Person)]','Checkouts Page 1 (e57) [US SMB Orders Exist (Person)]',	
                 'Checkouts [US SMB Orders Exist (Person)]','Orders  [US SMB Orders Exist (Person)]']
    for i in metric_cols:
        df[i] = pd.to_numeric(df[i], errors='coerce').fillna(0)
    agg = df.groupby('Person ID').agg({
        'Minute': ['min', 'max'],
        'Events [US SMB Orders Exist (Person)]': 'sum',
        'Visitor Registration (e28) [US SMB Orders Exist (Person)]': 'sum',
        'Page Views [US SMB Orders Exist (Person)]': 'sum',
        'Product Views [US SMB Orders Exist (Person)]': 'sum',
        'Cart Additions [US SMB Orders Exist (Person)]': 'sum',
        'Checkouts Page 1 (e57) [US SMB Orders Exist (Person)]': 'sum',
        'Checkouts [US SMB Orders Exist (Person)]': 'sum',
        'Orders  [US SMB Orders Exist (Person)]': 'sum',
        'Platform Dataset Name': lambda s: sorted(s.dropna().unique().tolist()),
        'Page Type (v15)': lambda s: dict(pd.Series(s).value_counts()) 
        
    }).reset_index()
    agg.columns = [
        'Person ID',
        'first_seen', 'last_seen',
        'event_sum',
        'registration_sum',
        'page_views_sum',
        'product_views_sum',
        'cart_additions_sum',
        'checkouts_page_1_sum',
        'checkouts_sum',
        'orders_sum',
        'platforms',
        'page_types_count'       
    ]
    def compress_consecutive(seq):
        seq= [str(x) for x in seq]
        if not seq:
            return ' '
        out = [seq[0]]
        for v in seq[1:]:
            if v != out[-1]:
                out.append(v)
        return '>'.join(out)
    path=(
        df.sort_values(['Person ID', 'Minute'])
        .groupby('Person ID')['Page Type (v15)']    
        .apply(lambda s:compress_consecutive(s.fillna('No value').tolist()))
        .reset_index(name='Page_path')
    )
    result=agg.merge(path, on='Person ID', how='left')

    df_sorted = df.sort_values(['Person ID', 'Minute']).copy()
    df_sorted['time_diff'] = df_sorted.groupby('Person ID')['Minute'].diff()
    df_sorted['new_session'] = (df_sorted['time_diff'] > pd.Timedelta(minutes=30)).fillna(True)
    df_sorted['session_id'] = df_sorted.groupby('Person ID')['new_session'].cumsum()

    #Calculate session durations
    session_times = df_sorted.groupby(['Person ID', 'session_id']).agg(
        session_start=('Minute', 'min'),
        session_end=('Minute', 'max')

    ).reset_index()

    session_times['session_duration'] = (
        session_times['session_end'] - session_times['session_start']

    ).dt.total_seconds().div(60)

    # Add 30 mins for session expiry only if session_end ≠ last event of day
    session_times['session_duration'] += 30
    #Aggregate session durations per person
    session_summary = session_times.groupby('Person ID')['session_duration'].sum().reset_index()
    session_summary.rename(columns={'session_duration': 'journey_minutes'}, inplace=True)
    # Step 8: Merge with original result
    result = result.merge(session_summary, on='Person ID', how='left')
    return result

df_agg = aggregate_user_journey(df)
print(df_agg.head())
df_agg.to_excel('cja_aggregated_2.xlsx',sheet_name="CJA" , index=False)

import os
print(os.getcwd())