# simplon // data engineer // 2025-10-14
# Jean-Thomas Miquelot
# data starter pack - projet 1


import pandas as pd
import json
import os
import sqlite3

out_folder_path = 'data/out'

#importation et filtrage du fichier customers.csv
customers = pd.read_csv("data/input/customers.csv")
customers_active = customers[customers["is_active"]]

#importation et aggrégation du fichier refunds.csv
refunds = pd.read_csv("data/input/refunds.csv")
refunds_agg = refunds.groupby('order_id').agg({'refund_id':'first','amount':'sum','reason':'first','created_at':'first'})
refunds_agg = refunds_agg.rename(columns={'created_at':'refund_created_at'})

#récupération du nom des fichiers json
fichiers = os.listdir("data/input/")
fichiers_json = [i for i in fichiers if i.startswith("orders") ]


liste_df_clean = []
liste_df_negatifs = []

for fichier in fichiers_json:
    with open(f"data/input/{fichier}", "r") as f:
        json_file = json.load(f)
        print(f"data/input/{json_file}")
        df = pd.json_normalize(json_file, record_path="items",meta=["order_id","customer_id","channel","created_at","payment_status"])
        df_neg = df[df['unit_price']< 0]
        df_clean = df[(df["unit_price"]> 0) & (df["payment_status"]=="paid")].drop_duplicates()
     
        liste_df_clean.append(df_clean)
        liste_df_negatifs.append(df_neg)

#concaténation de tous les dataframe orders
df_all_orders = pd.concat(liste_df_clean,ignore_index=True)
df_negatifs = pd.concat(liste_df_negatifs,ignore_index=True)

#concaténation des trois df orders/customers/refunds
# sur customers : pas de "how=" pour avoir une jointure inner, supprime les orders faites par des clients non actifs
df_orders_customers = df_all_orders.merge(customers_active,left_on="customer_id", right_on="customer_id")
df_final = df_orders_customers.merge(refunds_agg,how='left',left_on='order_id',right_on='order_id')

#renommer les colonnes
df_final = df_final.rename(columns={'created_at':'date','qty':'items_sold','amount':'refunds_eur'})

# création et calcul des colonnes refunds_eur & gross_revenue & net_revenue
df_final['refunds_eur'] = df_final['refunds_eur'].fillna(0)
df_final['gross_revenue_eur'] = (df_final['items_sold']*df_final['unit_price'])
df_final['net_revenue_eur'] = df_final['gross_revenue_eur']+ df_final['refunds_eur']

#suppression de l'heure
df_final['date'] = df_final['date'].str[:10]

#récupération des dates uniques du dataframe
liste_dates_raw = df_final['date'].tolist()
liste_dates_uniques = list(set(liste_dates_raw))
liste_dates_uniques.sort()




#export des csv journalier
for date_unique in liste_dates_uniques:
    df = df_final[df_final['date'].str.contains(date_unique)]
    df = df.groupby(['date','city','channel']).agg({'order_id':'nunique','customer_id':'nunique','items_sold':'sum','gross_revenue_eur':'sum','refunds_eur':'sum','net_revenue_eur':'sum'}).reset_index()
    csv_name=f"daily_summary_{date_unique.replace('-','')}"
    df.to_csv(f"{out_folder_path}/{csv_name}.csv",decimal='.', float_format="%.2f", encoding='utf-8',index=False,sep=';',columns=['date','city','channel','order_id','customer_id','items_sold','gross_revenue_eur','refunds_eur','net_revenue_eur'])

#e création du df aggrégé par date/ville/channel
df_daily_city_sales = df_final.groupby(['date','city','channel']).agg({'order_id':'nunique','customer_id':'nunique','items_sold':'sum','gross_revenue_eur':'sum','refunds_eur':'sum','net_revenue_eur':'sum'}).reset_index()

#arrondissement des df uniquement pour l'envoi en sql
df_daily_city_sales =df_daily_city_sales.round(2)
df_final_round = df_final.round(2)


conn = sqlite3.connect("novadata.db")
df_final_round.to_sql(name="orders_clean",con=conn, if_exists='replace',index=True)
df_daily_city_sales.to_sql(name="daily_city_sales",con=conn, if_exists='replace',index=True)
conn.close()

