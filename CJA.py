import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import seaborn as sns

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
        'Page Type (v15)': lambda s: sorted(pd.Series(s).dropna().unique().tolist())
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
        'page_types_seen'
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
    result['journey_minutes']= (result['last_seen'] - result['first_seen']).dt.total_seconds().div(60)
    return result

df_agg = aggregate_user_journey(df)
print(df_agg.head())
df_agg.to_excel('cja_aggregated.xlsx',sheet_name="CJA" , index=False)

import os
print(os.getcwd())