
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title='Survey Analysis Dashboard', layout='wide')

@st.cache_data
def load_data():
    # Pastikan file excel ini di-upload ke GitHub repository yang sama
    master_df = pd.read_excel('master_response.xlsx')
    norm_df = pd.read_excel('norm_result.xlsx')
    return master_df, norm_df

try:
    master_long_df, percentile_norm = load_data()
    
    st.title('📊 Dashboard Analisis Parameter Produk')
    
    # Sidebar Filters
    st.sidebar.header('Filter Data')
    params_list = sorted(percentile_norm['parameter_clean'].unique())
    selected_param = st.sidebar.selectbox('Pilih Parameter:', params_list)
    
    relevant_scales = sorted(percentile_norm[percentile_norm['parameter_clean'] == selected_param]['scale'].unique())
    selected_scale = st.sidebar.selectbox('Pilih Skala:', relevant_scales)

    # Layout Columns
    col1, col2 = st.columns([1, 2])

    # Data Processing
    row = percentile_norm[(percentile_norm['parameter_clean'] == selected_param) & (percentile_norm['scale'] == selected_scale)]
    raw_data = master_long_df[(master_long_df['parameter_clean'] == selected_param) & (master_long_df['scale'] == selected_scale)]

    with col1:
        st.subheader(f'Summary: {selected_param}')
        if not row.empty:
            st.metric('Top 25% Mean', row['top25_mean_score'].values[0])
            st.metric('Mid 50% Mean', row['mid50_mean_score'].values[0])
            st.metric('Bot 25% Mean', row['bot25_mean_score'].values[0])
        else:
            st.warning('Data tidak ditemukan.')

    with col2:
        if not row.empty:
            fig, ax = plt.subplots(1, 2, figsize=(12, 5))
            
            # Plot 1: Mean Comparison
            means = [row['top25_mean_score'].values[0], row['mid50_mean_score'].values[0], row['bot25_mean_score'].values[0]]
            labels = ['Top 25%', 'Mid 50%', 'Bot 25%']
            sns.barplot(x=labels, y=means, ax=ax[0], palette='coolwarm', hue=labels, legend=False)
            ax[0].set_title('Mean Score Comparison')
            ax[0].set_ylim(0, selected_scale + 0.5)

            # Plot 2: Distribution
            sns.histplot(raw_data['score'], bins=int(selected_scale), kde=True, ax=ax[1], color='skyblue')
            ax[1].set_title(f'Raw Score Distribution (n={len(raw_data)})')
            
            st.pyplot(fig)

    st.divider()
    st.subheader('Detail Table')
    st.dataframe(row)

except FileNotFoundError:
    st.error('File data tidak ditemukan. Pastikan master_response.xlsx dan norm_result.xlsx ada di repository.')
