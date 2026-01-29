import streamlit as st
import pandas as pd
import plotly.express as px

# 1. Page setup
st.set_page_config(
    page_title="Bengaluru VC & Angel Investors Dashboard",
    layout="wide"
)

# 2. Title
st.title("📊 Bengaluru Venture Capital & Angel Investors Dashboard")
st.write("Analysis of VC firms and Angel Investors based out of Bengaluru")


# 3. Load and Clean Data
@st.cache_data
def load_data():
    # quoting=3 tells pandas to ignore quotes so it can see the commas
    df = pd.read_csv("investors.csv", quoting=3)

    # Remove quotes and extra spaces from headers
    df.columns = df.columns.str.replace('"', '').str.strip()

    # Remove quotes from the actual data rows
    df = df.replace('"', '', regex=True)

    # Convert 'Startups_Funded' to numeric (just in case it's read as text)
    df['Startups_Funded'] = pd.to_numeric(df['Startups_Funded'], errors='coerce')

    return df


try:
    df = load_data()

    # 4. Sidebar filters
    st.sidebar.header("🔍 Filters")

    # Safety check: if 'Sector' is still missing, show what columns were found
    if 'Sector' not in df.columns:
        st.error(f"Could not find 'Sector'. Columns found: {list(df.columns)}")
    else:
        sector_filter = st.sidebar.multiselect(
            "Select Sector",
            options=df["Sector"].unique(),
            default=df["Sector"].unique()
        )

        type_filter = st.sidebar.multiselect(
            "Select Investor Type",
            options=df["Investor_Type"].unique(),
            default=df["Investor_Type"].unique()
        )

        # Apply Filters
        filtered_df = df[
            (df["Sector"].isin(sector_filter)) &
            (df["Investor_Type"].isin(type_filter))
            ]

        # 5. KPI Section
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Investors", filtered_df["Investor_Name"].nunique())
        col2.metric("VC Firms", filtered_df[filtered_df["Investor_Type"] == "VC"].shape[0])
        col3.metric("Angel Investors", filtered_df[filtered_df["Investor_Type"] == "Angel"].shape[0])
        col4.metric("Sectors Covered", filtered_df["Sector"].nunique())

        # 6. Charts
        st.subheader("📈 Investors by Sector")
        fig1 = px.bar(
            filtered_df,
            x="Sector",
            y="Startups_Funded",
            color="Investor_Type",
            barmode="group",
            title="Sector-wise Startup Investments"
        )
        st.plotly_chart(fig1, use_container_width=True)

        st.subheader("🥧 VC vs Angel Distribution")
        fig2 = px.pie(
            filtered_df,
            names="Investor_Type",
            title="VC vs Angel Ratio",
            hole=0.4
        )
        st.plotly_chart(fig2)

        # 7. Data table
        st.subheader("📋 Investor Details")
        st.dataframe(filtered_df, use_container_width=True)

except FileNotFoundError:
    st.error("File 'investors.csv' not found. Please ensure it is in the same folder.")
except Exception as e:
    st.error(f"An unexpected error occurred: {e}")