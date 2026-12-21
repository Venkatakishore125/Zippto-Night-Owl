"""Rebuild cleaned order data from challenge source files in data/raw/."""
from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"
OUT=ROOT/"data"/"processed"
OUT.mkdir(parents=True,exist_ok=True)
orders=pd.read_csv(RAW/"orders.csv")
stores=pd.read_csv(RAW/"stores.csv")
assignment=pd.read_csv(RAW/"experiment_assignment.csv")
rider_costs=pd.read_csv(RAW/"cost_rider_by_hour.csv").set_index("hour")["rider_cost_per_order"].to_dict()
cost=json.loads((RAW/"cost_sheet.json").read_text())

app=orders.source_system.eq("app")
utc=pd.Series(pd.NaT,index=orders.index,dtype="datetime64[ns, UTC]")
utc.loc[app]=pd.to_datetime(orders.loc[app,"created_at"]).dt.tz_localize("Asia/Kolkata").dt.tz_convert("UTC")
utc.loc[~app]=pd.to_datetime(orders.loc[~app,"created_at"],utc=True)
orders["created_at_ist"]=utc.dt.tz_convert("Asia/Kolkata")
orders["priority"]=orders.source_system.map({"app":0,"legacy_pos":1}).fillna(2)
orders=orders.sort_values("priority").drop_duplicates("order_id",keep="first").copy()
orders["city_clean"]=orders.store_id.map(stores.set_index("store_id").city)

refunds=orders.loc[orders.status.eq("REFUNDED")].copy()
refunds["base_order_id"]=refunds.order_id.str.replace(r"-R$","",regex=True)
refunds["refund_gmv"]=(-refunds.gmv).clip(lower=0)
refund_map=refunds.groupby("base_order_id").refund_gmv.sum()

clean=orders.loc[orders.status.eq("DELIVERED") & (~orders.is_test.astype(bool))].copy()
clean["refund_gmv"]=clean.order_id.map(refund_map).fillna(0)
clean["discount"]=clean.discount.fillna(0)
clean["delivery_fee"]=clean.delivery_fee.fillna(0)
clean["hour"]=clean.created_at_ist.dt.hour
clean["local_date"]=clean.created_at_ist.dt.date.astype(str)
clean["is_night"]=clean.hour.lt(4)
clean["week_start"]=clean.created_at_ist.dt.tz_localize(None).dt.to_period("W-SUN").apply(lambda p:str(p.start_time.date()))
clean["hour_band"]=pd.cut(clean.hour,[0,4,8,12,16,20,24],right=False,
    labels=["00–03 Night","04–07 Early morning","08–11 Morning","12–15 Afternoon","16–19 Evening","20–23 Late evening"]).astype(str)
clean["rider_cost"]=clean.hour.map(rider_costs)
clean["packaging_cost"]=cost["packaging_cost_per_order"]
clean["net_revenue"]=cost["gross_margin_on_goods"]*(clean.gmv-clean.refund_gmv-clean.discount)+clean.delivery_fee
clean["variable_margin"]=clean.net_revenue-clean.rider_cost-clean.packaging_cost

launch=pd.Timestamp("2026-09-28 00:00:00",tz="Asia/Kolkata")
last_day=clean.created_at_ist.max().date()
dates=pd.date_range(pd.Timestamp("2026-09-28").date(),last_day,freq="D")
night_stores=stores.loc[stores.night_enabled.astype(bool),["store_id","city"]]
ledger=pd.MultiIndex.from_product([night_stores.store_id.tolist(),dates.date],names=["store_id","night_date"]).to_frame(index=False)
ledger=ledger.merge(night_stores,on="store_id",how="left")
n=clean.loc[(clean.created_at_ist>=launch)&clean.is_night].copy()
n["night_date"]=n.created_at_ist.dt.date
counts=n.groupby(["store_id","night_date"]).order_id.nunique().rename("order_count").reset_index()
ledger=ledger.merge(counts,on=["store_id","night_date"],how="left")
ledger["order_count"]=ledger.order_count.fillna(0).astype(int)
ledger["fixed_cost"]=cost["night_store_cost_per_store_per_night_inr"]
ledger["allocated_cost_per_order"]=np.where(ledger.order_count>0,ledger.fixed_cost/ledger.order_count,0)
ledger["unallocated_cost"]=np.where(ledger.order_count==0,ledger.fixed_cost,0)
lookup=ledger.set_index(["store_id","night_date"]).allocated_cost_per_order.to_dict()
clean["night_store_cost_allocated"]=0.0
mask=(clean.created_at_ist>=launch)&clean.is_night
clean.loc[mask,"night_store_cost_allocated"]=[
    lookup.get((s,pd.Timestamp(d).date()),0.0)
    for s,d in zip(clean.loc[mask,"store_id"],clean.loc[mask,"local_date"])
]
clean["contribution_margin"]=clean.variable_margin-clean.night_store_cost_allocated
clean=clean.merge(assignment[["customer_id","experiment_group"]],on="customer_id",how="left")
clean["created_at_ist"]=clean.created_at_ist.astype(str)
keep=["order_id","customer_id","store_id","city_clean","created_at_ist","local_date","week_start","hour","hour_band",
      "is_night","gmv","refund_gmv","discount","delivery_fee","promised_minutes","delivered_minutes",
      "rider_cost","packaging_cost","net_revenue","variable_margin","night_store_cost_allocated",
      "contribution_margin","experiment_group"]
clean[keep].to_csv(OUT/"cleaned_orders.csv.gz",index=False,compression="gzip")
ledger.to_csv(OUT/"store_night_costs.csv",index=False)
print(f"Saved {len(clean):,} cleaned delivered orders.")
