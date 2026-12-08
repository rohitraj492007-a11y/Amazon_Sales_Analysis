import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import plotly.express as px
import os
import warnings
warnings.filterwarnings("ignore")

st.set_page_config(
    page_title = "Amazon Sales",
    page_icon=":bar_chart:",
    layout = "wide"
)
st.title("📊 Amazon Sales Analysis")
f1= st.file_uploader("file_folder:Upload a file",type="csv")
if f1 is not None:
    filename=f1.name
    df = pd.read_csv(filename,encoding= "ISO-8859-1")
else:
    os.chdir(r"C:\Users\acer\OneDrive\Desktop\data analytics")
    df= pd.read_csv("Amazon.csv",encoding = "ISO-8859-1")

col1,col2 = st.columns((2))
df["OrderDate"] = pd.to_datetime(df["OrderDate"])

startDate= pd.to_datetime(df["OrderDate"]).min()
endDate= pd.to_datetime(df["OrderDate"]).max()

with col1:
    date1= pd.to_datetime(st.date_input("Start Date",startDate))
with col2:
    date2 = pd.to_datetime(st.date_input("End Date", endDate))

df = df[(df["OrderDate"] >= date1)&(df["OrderDate"]<= date2)].copy()
st.sidebar.header("Choose your filter: ")

region = st.sidebar.multiselect("Pick your Country",df["Country"].unique())
if not region :
    df2= df.copy()
else:
    df2 = df[df["Country"].isin(region)]

state = st.sidebar.multiselect("Pick your Category",df2["Category"].unique())
if not state :
    df3 = df2.copy()
else:
    df3 = df2[df2["Category"].isin(state)]

cash = st.sidebar.multiselect("Pick payment method",df3["PaymentMethod"].unique())


if not region and not state and not cash:
    filtered_df = df
elif not state and not cash:
    filtered_df = df[df["Country"].isin(region)]

elif not region and not cash :
    filtered_df= df[df["Category"].isin(state)]

elif state and cash:
    filtered_df = df3[df["Category"].isin(state) & df3["PaymentMethod"].isin(cash)]

elif region and cash:
    filtered_df = df3[df["Category"].isin(region) & df3["PaymentMethod"].isin(cash)]

elif state and region:
    filtered_df = df3[df["Category"].isin(region) & df3["PaymentMethod"].isin(state)]

elif cash:
    filtered_df = df3[df3["PaymentMethod"].isin(cash)]

else:
    filtered_df = df3[df3["PaymentMethod"].isin(cash) & df3["Category"].isin(state) & df3["Country"].isin(region)]

cat_df = filtered_df.groupby(["Brand"],as_index = False)["Quantity"].sum()

with col1:
    st.subheader("Brand wise Sales")
    fig = px.bar(cat_df,x="Brand",y="Quantity",template= "seaborn",color_discrete_sequence = px.colors.sequential.Plasma)
    st.plotly_chart(fig,use_container_width = True,height = 400)
with col2:
    st.subheader("Country wise Sales")
    fig = px.pie(filtered_df,names = "Country",values="Quantity" ,hole=0.5)
    fig.update_traces(text=filtered_df["Country"],textposition ="outside")
    st.plotly_chart(fig,use_container_width =True,height = 400)

cl1 ,cl2 = st.columns(2)
with cl1:
    with st.expander("Brand_ViewData"):
        st.write(cat_df.style.background_gradient(cmap = "Blues"))
        csv = cat_df.to_csv(index = False).encode("utf-8")
        st.download_button("Download Data",data=csv,file_name="cat.csv",mime="text/csv",
                           help = "click here to download data as a csv file")


with cl2:
    with st.expander("Country_ViewData"):
        region = filtered_df.groupby("Country",as_index = False)["Quantity"].sum()
        st.write(region.style.background_gradient(cmap = "Oranges"))
        csv = cat_df.to_csv(index = False).encode("utf-8")
        st.download_button("Download Data",data=csv,file_name="Country.csv",mime="text/csv",
                           help = "click here to download data as a csv file")


filtered_df["month_year"] = filtered_df["OrderDate"].dt.to_period("M")
st.subheader("Time Series Analysis")

lineChart = pd.DataFrame(filtered_df.groupby(filtered_df["month_year"].dt.strftime("%Y : %b"))["Quantity"].sum()).reset_index()
fig2= px.line(lineChart, x= "month_year", y= "Quantity",labels = {"Quantity":"Amount"},height= 500,width =1000, template= "gridon")
st.plotly_chart(fig2,use_container_width=True)

with st.expander("View Data of TimeSeries"):
    st.write(lineChart.T.style.background_gradient(cmap = "Oranges"))
    csv = lineChart.to_csv(index = False).encode("utf-8")
    st.download_button("Download Data",data=csv,file_name="TimeSeries.csv",mime = "text/csv")

chart1,chart2 = st.columns(2)
with chart1:
    st.subheader("category wise Sales")
    fig = px.pie(filtered_df,values="Quantity",names="Category",template="gridon")
    st.plotly_chart(fig,use_container_width = True)

with chart2:
    st.subheader("Sales with payment method")
    fig = px.pie(filtered_df,values="Quantity",names="PaymentMethod")
    st.plotly_chart(fig,use_container_width = True)

import plotly.figure_factory as ff
st.subheader("point right: Month wise Sub-Category Summary")
with st.expander("Summary Table"):
    df_sample= df[0:5][["Country","State","City","Category","Quantity"]]
    fig= ff.create_table(df_sample, colorscale = "cividis")
    st.plotly_chart(fig,use_container_width =True)

    st.markdown("Month wise sub-Category Table")
    filtered_df["month"]= filtered_df["OrderDate"].dt.month_name()
    sub_category_Year=pd.pivot_table(data = filtered_df,values= "Quantity",index = "Category",columns= "month")
    st.write(sub_category_Year.style.background_gradient(cmap = "Oranges"))



