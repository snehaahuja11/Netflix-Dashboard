import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Netflix Dashboard", layout="wide")

st.header("Netflix Dashboard")


@st.cache_data
def load_data():
    df = pd.read_csv("netflix_titles.csv")
    df["date_added"] = pd.to_datetime(df["date_added"], errors="coerce")
    return df


# Load the data
df = load_data()


# Sidebar Filters
st.sidebar.header("Dashboard Filters")

cnttype = st.sidebar.multiselect(
    label="Select content type:",
    options=df["type"].dropna().unique(),
    default=df["type"].dropna().unique()
)
cnts = df["country"].str.split(",").explode()
cnts.dropna().unique()
cnt=st.sidebar.multiselect(
    label="Choose your Country:",
    options=cnts.dropna().unique()
)

rating = st.sidebar.multiselect(
    label="Rating:",
    options=df["rating"].dropna().unique()
)

year=st.sidebar.slider(
    label="year:",
    min_value=df["release_year"].dropna().min(),
    max_value=df["release_year"].dropna().max(),
    value=(1990,2022)
)

fil_df=df[df["type"].isin(cnttype)]
if cnt:
    fil_df = fil_df[fil_df["country"]
                    .fillna("").apply(
        lambda x: any(
            c.strip() in cnt
            for c in x.split(",")
    ))]

if rating:
    fil_df=fil_df[fil_df["rating"].isin(rating)]

if year:
    fil_df=fil_df[
        (fil_df["release_year"]>=year[0])
        &
        (fil_df["release_year"]<=year[1])
    ]


col1,col2,col3,col4 = st.columns(4)

tottitles=len(fil_df)
totcnt=len(cnts.dropna().unique()) if not cnt else len(cnt)
totmov=len(fil_df[fil_df["type"]=="Movie"])
totshows=len(fil_df[fil_df["type"]=="TV Show"])
col1.metric("Total Titles:",tottitles)
col2.metric("Countries",totcnt)
col3.metric("Movies",totmov)
col4.metric("TV Shows",totshows)

st.divider()
col1, col2 = st.columns(2)
with col1:
    st.subheader("Movies Vs TV Shows")
    data = fil_df["type"].value_counts()
    fig = px.pie(
        data,
        names=data.index,
        values = data.values
    )
    st.plotly_chart(fig)
with col2:
    st.subheader("Content Added Over Years")
    data=fil_df["release_year"].value_counts().sort_index()
    fig = px.line(
        data,
        x= data.index,
        y=data.values,
        markers=True
    )
    st.plotly_chart(fig)
st.divider()
col1,col2=st.columns(2)

with col1:
    st.subheader("Top Countries Producing Content")
    data = (
        fil_df["country"].str.split(",").explode().str.strip().value_counts().head(10)
    )
    fig = px.bar(
        data,
        x=data.index,
        y=data.values,
        color=data.values,
        color_continuous_scale="Reds",
    )
    fig.update_layout(
        xaxis_title="Content Count",
        yaxis_title="Countries",

    )
    st.plotly_chart(fig,width="stretch")
with col2:
    st.subheader("Rating Distribution")
    data = fil_df["rating"].value_counts()
    fig = px.bar(data,x=data.index,y=data.values,color_continuous_scale="Reds")
    fig.update_layout(xaxis_title="Rating",yaxis_title="Count")
    st.plotly_chart(fig,width="stretch")
st.divider()
st.subheader("Top Genres")
genres=fil_df["listed_in"].str.split(",").explode()
data = genres.value_counts().head(10)
fig = px.bar(
    data,
    x=data.index,
    y=data.values,
    color=data.values,
    color_continuous_scale="Reds"
)
fig.update_layout(
    xaxis_title="Genres",
    yaxis_title="Count"
)
st.plotly_chart(fig,width="stretch")

st.divider()
st.subheader("Global Distribution")
data = fil_df["country"].str.split(",").explode().value_counts().reset_index()
data.columns=["Country","Count"]
fig = px.choropleth(
    data,
    locations="Country",
    locationmode="country names",
    color="Count",
    color_continuous_scale="Reds"
)
st.plotly_chart(fig,width="stretch")
st.divider()
st.subheader("Dataset Preview")
txtsrc=st.text_input("Enter Title To Search")
if txtsrc:
    data=fil_df[fil_df["title"].fillna("").str.contains(txtsrc,case=False)]
    st.write(data)