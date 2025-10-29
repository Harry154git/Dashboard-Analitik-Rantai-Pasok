import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Mengkonfigurasi halaman dashboard
st.set_page_config(
    page_title="Dashboard Rantai Pasok DataCo",
    layout="wide"
)

st.markdown("""
<style>
    [data-testid="stSidebar"] {
        background-color: #194466;
    }

    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3, 
    [data-testid="stSidebar"] label {
        color: #FCFEFE;
    }
    
    [data-testid="stSidebar"] .st-emotion-cache-16txtl3,
    [data-testid="stSidebar"] p {
        color: #FCFEFE;
    }

    [data-baseweb="tag"] {
        background-color: #FFA913 !important;
        color: #194466 !important;
    }
    
    [data-baseweb="tag"] span[role="button"] {
        color: #194466 !important;
    }
    
    .profile-section {
        text-align: center;
        padding: 1.5rem 1rem;
        border-bottom: 1px solid rgba(255,255,255,0.1);
        margin-bottom: 1rem;
    }
    .profile-img {
        font-size: 4rem;
        margin-bottom: 0.5rem;
    }
    
    [data-testid="stMain"] {
        background-color: #E2E5EC;
        padding-bottom: 0rem;
    }

    .kpi-card {
        padding: 20px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
        height: 150px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .kpi-card h3 { /* Label KPI */
        margin: 0;
        font-size: 1rem;
        font-weight: 500;
        line-height: 1.3;
    }
    
    .kpi-card h2 { /* Nilai KPI */
        margin: 0.5rem 0 0 0;
        font-size: 2.2rem;
        font-weight: 700;
    }

    .kpi-card-1 {
        background-color: #194466;
        color: #FCFEFE;
    }
    .kpi-card-1 h3 {
         color: rgba(255,255,255,0.8);
    }

    .kpi-card-light {
        background-color: #FCFEFE;
        color: #111111;
    }
     .kpi-card-light h3 {
         color: #111111;
         opacity: 0.7;
    }
    .kpi-card-light h2 {
         color: #111111;
    }
    
    [data-testid="stMain"] h1 {
        font-size: 2.25rem; 
        padding-top: 0rem;
        margin-top: 0rem;
    }
    
    [data-testid="stPlotlyChart"] {
        box-shadow: 0 6px 20px rgba(0,0,0,0.1);
    }
    
</style>
""", unsafe_allow_html=True)

# Melakukan Load Data
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('DataCoSupplyChainDataset.csv', encoding='latin1')
    except FileNotFoundError:
        st.error("File 'DataCoSupplyChainDataset.csv' tidak ditemukan. Harap unggah file tersebut.")
        return pd.DataFrame()
    
    # Cleaning Data
    df.columns = df.columns.str.strip()
    df['order date (DateOrders)'] = pd.to_datetime(df['order date (DateOrders)'], errors='coerce')
    df = df.dropna(subset=['order date (DateOrders)'])
    df = df.drop_duplicates(subset=['Order Id', 'Order Item Id'])

    # Membuat Metrik Baru 
    df['delivery_diff_days'] = df['Days for shipping (real)'] - df['Days for shipment (scheduled)']
    df['profit_margin_percent'] = np.where(
        df['Sales'] > 0, 
        (df['Benefit per order'] / df['Sales']) * 100, 
        0
    )
    df['status_keterlambatan'] = np.where(df['delivery_diff_days'] > 0, 'Terlambat', 'Tepat Waktu')

    return df

df = load_data()

# Fitur Sidebar dan Filter
if not df.empty:
    
    st.sidebar.markdown("""
    <div class="profile-section">
        <div class="profile-img">👤</div>
        <h3 style="color: white; margin: 0; font-size: 1.2rem;">DASHBOARD USER</h3>
        <p style="color: rgba(255,255,255,0.7); font-size: 0.85rem; margin: 0.5rem 0 0 0;">Supply Chain Manager</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.sidebar.header("Filter Dashboard")

    # Filter ke 1 : Rentang Tanggal
    min_date = df['order date (DateOrders)'].min().date()
    max_date = df['order date (DateOrders)'].max().date()
    date_range = st.sidebar.date_input(
        "Pilih Rentang Tanggal Order",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    # Filter ke 2 : Market atau wilayah
    all_markets = df['Market'].unique()
    selected_markets = st.sidebar.multiselect(
        "Pilih Market",
        options=all_markets,
        default=all_markets
    )
    
    # Filter ke 3 : Department
    all_departments = df['Department Name'].unique()
    selected_departments = st.sidebar.multiselect(
        "Pilih Departemen",
        options=all_departments,
        default=all_departments
    )

    # Menerapkan Filter ke Data
    if len(date_range) == 2:
        start_date, end_date = date_range
        df_filtered = df[
            (df['order date (DateOrders)'].dt.date >= start_date) &
            (df['order date (DateOrders)'].dt.date <= end_date) &
            (df['Market'].isin(selected_markets)) &
            (df['Department Name'].isin(selected_departments))
        ]
    else:
        df_filtered = pd.DataFrame() 
else:
    df_filtered = pd.DataFrame()


# Menampilan Dashboard 
st.title("Dashboard Analitik Rantai Pasok dan Profitabilitas")

if df_filtered.empty and not df.empty:
    st.warning("Tidak ada data untuk filter yang dipilih. Harap sesuaikan filter Anda.")
elif not df.empty:
    
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    # Menghitung nilai KPI
    total_sales = df_filtered['Sales'].sum()
    total_profit = df_filtered['Benefit per order'].sum()
    avg_margin = df_filtered['profit_margin_percent'].mean()
    late_deliveries = df_filtered[df_filtered['status_keterlambatan'] == 'Terlambat']['Order Id'].nunique()
    total_orders = df_filtered['Order Id'].nunique()
    late_rate = (late_deliveries / total_orders) * 100 if total_orders > 0 else 0
    
    # Tampilkan KPI
    with kpi1:
        st.markdown(f"""
        <div class="kpi-card kpi-card-1">
            <h3>Total Penjualan (Sales)</h3>
            <h2>$ {total_sales:,.0f}</h2>
        </div>
        """, unsafe_allow_html=True)

    with kpi2:
        st.markdown(f"""
        <div class="kpi-card kpi-card-light">
            <h3>Total Profit</h3>
            <h2>$ {total_profit:,.0f}</h2>
        </div>
        """, unsafe_allow_html=True)

    with kpi3:
        st.markdown(f"""
        <div class="kpi-card kpi-card-light">
            <h3>Rata-rata Margin Profit</h3>
            <h2>{avg_margin:.2f}%</h2>
        </div>
        """, unsafe_allow_html=True)
        
    with kpi4:
        st.markdown(f"""
        <div class="kpi-card kpi-card-light">
            <h3>Tingkat Keterlambatan</h3>
            <h2>{late_rate:.2f}%</h2>
        </div>
        """, unsafe_allow_html=True)


    st.markdown("---")

    # Visualisasi 1 : Grouped Line Chart
    
    df_monthly_sales_mode = df_filtered.set_index('order date (DateOrders)') \
                                       .groupby([pd.Grouper(freq='MS'), 'Shipping Mode'])['Sales'] \
                                       .sum().reset_index()

    fig_line_sales_mode = px.line(
        df_monthly_sales_mode, 
        x='order date (DateOrders)', 
        y='Sales', 
        color='Shipping Mode',
        markers=True,
        labels={'order date (DateOrders)': 'Bulan', 'Sales': 'Total Penjualan', 'Shipping Mode': 'Mode Pengiriman'},
        color_discrete_sequence=px.colors.qualitative.Plotly 
    )
    
    fig_line_sales_mode.update_layout(
        paper_bgcolor='#FCFEFE',
        plot_bgcolor='#FCFEFE',
        title=dict(
            text="Tren Penjualan Bulanan per Mode Pengiriman",
            font=dict(size=20, color="#111111"),
            x=0.04,
            y=0.9
        ),
        margin=dict(t=100, l=40, r=40, b=40)
    )
    st.plotly_chart(fig_line_sales_mode, use_container_width=True)

    # Visualisasi ke 2 : Treemap (Wajib 2)
    
    df_late_market = df_filtered[df_filtered['status_keterlambatan'] == 'Terlambat']
    market_delay_count = df_late_market.groupby('Market')['Order Id'].nunique().reset_index(name='Jumlah Keterlambatan')
    
    if not market_delay_count.empty:
        fig_treemap_delay = px.treemap(
            market_delay_count,
            path=['Market'],
            values='Jumlah Keterlambatan',
            color='Jumlah Keterlambatan', 
            color_continuous_scale='Reds'
        )
        
        fig_treemap_delay.update_layout(
            paper_bgcolor='#FCFEFE',
            plot_bgcolor='#FCFEFE',
            title=dict(
                text="Proporsi Keterlambatan per Wilayah",
                font=dict(size=20, color="#111111"),
                x=0.04,
                y=0.95
            ),
            margin=dict(t=100, l=40, r=40, b=40)
        )
        st.plotly_chart(fig_treemap_delay, use_container_width=True)
    else:
        st.info("Tidak ada data keterlambatan untuk filter yang dipilih.")

    # Visualisasi ke 3 : Bar Chart
    
    profit_by_dept = df_filtered.groupby('Department Name')['Benefit per order'].sum().reset_index().sort_values('Benefit per order', ascending=False)
    
    fig_bar_profit = px.bar(
        profit_by_dept,
        x='Benefit per order',
        y='Department Name',
        orientation='h',
        color='Benefit per order', 
        color_continuous_scale=px.colors.sequential.Viridis, 
        labels={'Benefit per order': 'Total Profit ($)', 'Department Name': 'Departemen'}
    )
    
    fig_bar_profit.update_layout(
        paper_bgcolor='#FCFEFE',
        plot_bgcolor='#FCFEFE',
        title=dict(
            text="Analisis Profitabilitas Departemen",
            font=dict(size=20, color="#111111"),
            x=0.04,
            y=0.95
        ),
        margin=dict(t=100, l=40, r=40, b=40)
    )
    st.plotly_chart(fig_bar_profit, use_container_width=True)