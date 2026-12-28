import streamlit as st
import pandas as pd
import plotly.express as px
import seaborn as sns
import matplotlib.pyplot as plt
import Connector  # Import MongoDB Connection

# Streamlit Page Config
st.set_page_config(page_title="Website Analytics Dashboard", layout="wide")

# Fetch Data from MongoDB
collection = Connector.get_collection()
data = list(collection.find())
df = pd.DataFrame(data)
df.columns = df.columns.str.strip()  # Clean column names

# Country Mapping
country_map = {
    "1": "Australia", "2": "Austria", "3": "Belgium", "4": "British Virgin Islands",
    "5": "Cayman Islands", "6": "Christmas Island", '7': "Croatia", '8': "Cyprus",
    '9': "Czech Republic", '10': "Denmark", "11": "Estonia", "12": "unidentified",
    "13": "Faroe Islands", "14": "Finland", "15": "France", "16": "Germany",
    '17': "Greece", "18": "Hungary", "19": "Iceland", "20": "India",
    "21": "Ireland", "22": "Italy", "23": "Latvia", "24": "Lithuania",
    "25": "Luxembourg", "26": "Mexico", "27": "Netherlands", "28": "Norway",
    "29": "Poland", "30": "Portugal", "31": "Romania", '32': "Russia",
    '33': "San Marion", "34": "Slovakia", "35": "Slovenia", "36": "Spain",
    '37': "Sweden", "38": "Switzerland", "39": "Ukraine", "40": "United Arab Emirates",
    "41": "United Kingdom", "42": "USA", "43": "biz (.biz)", "44": "com (.com)",
    "45": "int (.int)", "46": "net (.net)", "47": "org (*.org)"
}
df["country"] = df["country"].astype("string").map(country_map)

# Product Category Mapping
page1_map = {1: "trousers", 2: "skirts", 3: "blouses", 4: "sale"}
df["page 1 (main category)"] = df["page 1 (main category)"].map(page1_map)

# Location Mapping
location_map = {
    1: "top left", 2: "top in the middle", 3: "top right",
    4: "bottom left", 5: "bottom in the middle", 6: "bottom right"
}
df["location"] = df["location"].map(location_map)

# Color Mapping
color_map = {
    1: "beige", 2: "black", 3: "blue", 4: "brown", 5: "burgundy",
    6: "gray", 7: "green", 8: "navy blue", 9: "of many colors",
    10: "olive", 11: "pink", 12: "red", 13: "violet", 14: "white"
}
df["colour"] = df["colour"].map(color_map)

# Model Photography Mapping
model_map = {1: "En face", 2: "Profile"}
df["model photography"] = df["model photography"].map(model_map)

# Month Mapping
month_map = {4: "April", 5: "May", 6: "June", 7: "July", 8: "August"}
df["month"] = df["month"].map(month_map)

# Price Category
df["price_category"] = df["price 2"].map({
    1: "above average", 2: "below average"
}).astype("category")

# Sidebar Filters
st.sidebar.header("Filters")
category_filter = st.sidebar.multiselect("Select Category:", df["page 1 (main category)"].dropna().unique())
month_filter = st.sidebar.multiselect("Select Month:", df["month"].dropna().unique())

if category_filter:
    df = df[df["page 1 (main category)"].isin(category_filter)]
if month_filter:
    df = df[df["month"].isin(month_filter)]

# Website Visitors by Country
st.title("Website Analytics Dashboard")

df_most_visitors = df.groupby("country")["session ID"].nunique().reset_index()
df_most_visitors.columns = ["country", "visitor_count"]

fig_map = px.choropleth(df_most_visitors, 
                     locations="country",
                     locationmode="country names",
                     color="visitor_count",
                     hover_name="country",
                     title="Website Visitors by Country",
                     color_continuous_scale="Viridis")

st.plotly_chart(fig_map)

# 1️ Product View Analysis by Price Category (Heatmap & Bar Chart)
st.subheader("Product View Analysis by Price Category")
df_price_category = df.groupby(["price", "page 1 (main category)"]).size().reset_index(name="views")
fig, ax = plt.subplots(figsize=(10, 6))
sns.heatmap(df_price_category.pivot(index="price", columns="page 1 (main category)", values="views"), cmap="coolwarm", ax=ax)
st.pyplot(fig)

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=df_price_category["price"], y=df_price_category["views"], hue=df_price_category["page 1 (main category)"], ax=ax)
st.pyplot(fig)

# 2️ Most Viewed Product Colors (Bar Chart)
st.subheader("Most Viewed Product Colors")
color_counts = df["colour"].value_counts().reset_index()
color_counts.columns = ["Color", "Views"]

# Define a color mapping dictionary
color_palette_map = {
    "beige": "#F5F5DC",
    "black": "#000000",
    "blue": "#0000FF",
    "brown": "#A52A2A",
    "burgundy": "#800020",
    "gray": "#808080",
    "green": "#008000",
    "navy blue": "#000080",
    "of many colors": "#808080",  # Neutral gray for mixed colors
    "olive": "#808000",
    "pink": "#FFC0CB",
    "red": "#FF0000",
    "violet": "#EE82EE",
    "white": "#FFFAFA"
}

# Apply the color mapping
bar_colors = color_counts["Color"].map(color_palette_map)

# Convert mapped colors to a list
bar_colors = color_counts["Color"].map(color_palette_map).tolist()

# Corrected Bar Chart with Mapped Colors
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=color_counts["Color"], y=color_counts["Views"], ax=ax, palette=bar_colors)
st.pyplot(fig)



# 3️ Product Views by Page Number (Bar Chart)
st.subheader("Product Views by Page Number")
page_counts = df["page"].value_counts().reset_index()
page_counts.columns = ["Page", "Views"]
fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(x=page_counts["Page"], y=page_counts["Views"], ax=ax)
st.pyplot(fig)

# 4️ Most Attractive Page Sections & Popular Colors (Bubble Chart)
st.subheader("Most Attractive Page Sections & Popular Colors")
df_section_color = df.groupby(["location", "colour"]).size().reset_index(name="views")
fig, ax = plt.subplots(figsize=(10, 6))
sns.scatterplot(x=df_section_color["location"], y=df_section_color["colour"], size=df_section_color["views"], sizes=(20, 200), ax=ax)
st.pyplot(fig)


# Bar Chart: Website Visitors
fig_bar = px.bar(df_most_visitors, x="country", y="visitor_count", text_auto=True, color="visitor_count",
                 title="Actual number of visits by country")

st.plotly_chart(fig_bar, use_container_width=True)

# 🏷️ Product Views by Location (Heatmap)
st.subheader("🛍️ Product Views by Location")
df_location_views = df.groupby(["location", "page 1 (main category)"]).size().reset_index(name="view_count")

fig_heatmap = px.density_heatmap(df_location_views, x="page 1 (main category)", y="location", z="view_count",
                                 color_continuous_scale="blues", title="Product Views by Location and Category")

st.plotly_chart(fig_heatmap)

# Product Category Views
df_product_views = df.groupby("page 1 (main category)")[["order"]].sum()
fig_pie = px.pie(df_product_views, names=df_product_views.index, values="order", 
                 title="Total Product Views per Category", hole=0.4)

st.plotly_chart(fig_pie)

# Heatmap: Price Category Views
df_product_views_by_price = df.groupby(["page 1 (main category)", "price_category"]).size().reset_index(name="view_count")
df_heatmap_data = df_product_views_by_price.pivot(index="page 1 (main category)", columns="price_category", values="view_count")

plt.figure(figsize=(10, 5))
sns.heatmap(df_heatmap_data, annot=True, fmt="d", cmap="Blues")
st.pyplot(plt)

# Model Photography Style Views
df_views_by_model = df.groupby(["model photography", "page 1 (main category)"])["order"].sum().reset_index(name="view_count")
fig_model = px.bar(df_views_by_model, x="model photography", y="view_count", color="page 1 (main category)", 
                   title="Which Model Photography Style Attracts More Views?")
st.plotly_chart(fig_model)

# Views per Country & Day
df_views_by_country_day = df.groupby(["country", "day"])[["order"]].sum().reset_index()
fig = px.scatter(df_views_by_country_day, 
                 x="country", 
                 y="day", 
                 color="order", 
                 size="order",
                 color_continuous_scale="plasma",  # Use 'plasma' for vibrant colors
                 title="Relationship Between Countries and Viewing Days")

st.plotly_chart(fig)


#python -m streamlit run "C:/Users/admin/Desktop/CODE/dashboard.py"