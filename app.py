import streamlit as st
import pandas as pd

st.set_page_config(page_title="Surgery Leads Funnel", layout="wide")
st.title("🏥 Surgery Leads Automation Dashboard")

# Upload File Section
uploaded_file = st.file_uploader("Upload your Surgery Leads CSV/Excel file", type=["csv", "xlsx"])

if uploaded_file is not None:
    if uploaded_file.name.endswith('.csv'):
        df = pd.read_csv(uploaded_file)
    else:
        df = pd.read_excel(uploaded_file)

    # Clean column names
    df.columns = df.columns.str.strip()

    # Calculate Funnel Metrics
    total_leads = len(df)
    booked = len(df[df['Status'].astype(str).str.strip() == 'Won']) if 'Status' in df.columns else 0
    showed = len(df[df['Cx Status'].astype(str).str.strip() == 'Show']) if 'Cx Status' in df.columns else 0
    
    # Check Surgeries Completed
    surg_col = 'Surgeries \nCompleted' if 'Surgeries \nCompleted' in df.columns else 'Surgeries Completed'
    if surg_col in df.columns:
        surgeries_done = len(df[df[surg_col].astype(str).str.strip().str.title() == 'Yes'])
    else:
        surgeries_done = 0

    # Display Funnel Scorecards
    st.markdown("### 📊 Conversion Funnel")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("1. Total Leads", total_leads)
    col2.metric("2. Booked (Won)", booked, f"{round((booked/total_leads)*100, 1)}%" if total_leads else "0%")
    col3.metric("3. Showed Up", showed, f"{round((showed/booked)*100, 1)}% of booked" if booked else "0%")
    col4.metric("4. Surgeries Done", surgeries_done, f"{round((surgeries_done/showed)*100, 1)}% of showed" if showed else "0%")

    st.markdown("---")

    # Filter Tables and Remarks
    col_left, col_right = st.columns(2)

    with col_left:
        st.subheader("❌ No Show Breakdown")
        if 'Cx Status' in df.columns:
            no_show_df = df[df['Cx Status'].astype(str).str.strip() == 'No Show']
            st.write(f"**Total No Shows:** {len(no_show_df)}")
            cols_to_show = [c for c in ['Date', 'Agent Name', 'Pet', 'Clinic', 'Why?', 'Lead Nurturing Summary'] if c in df.columns]
            st.dataframe(no_show_df[cols_to_show], use_container_width=True)

    with col_right:
        st.subheader("⚠️ Showed but No Surgery Done")
        if 'Cx Status' in df.columns and surg_col in df.columns:
            no_surg_df = df[(df['Cx Status'].astype(str).str.strip() == 'Show') & (df[surg_col].astype(str).str.strip().str.title() != 'Yes')]
            st.write(f"**Total Count:** {len(no_surg_df)}")
            cols_to_show = [c for c in ['Date', 'Agent Name', 'Pet', 'Clinic', 'Why?', 'Lead Nurturing Summary'] if c in df.columns]
            st.dataframe(no_surg_df[cols_to_show], use_container_width=True)
else:
    st.info("👋 Please drag and drop your Surgery Leads CSV or Excel file above to see the funnel summary.")
