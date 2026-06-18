
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title='Survey Analysis Dashboard', layout='wide')

@st.cache_data
def load_data():
    try:
        # Gunakan engine openpyxl untuk membaca excel
        master_df = pd.read_excel('master_response.xlsx', engine='openpyxl')
        norm_df = pd.read_excel('norm_result.xlsx', engine='openpyxl')
        return master_df, norm_df
    except Exception as e:
        st.error(f'Gagal memuat file: {e}')
        return None, None

master_long_df, percentile_norm = load_data()

if master_long_df is not None and percentile_norm is not None:
    st.title('📊 Dashboard Analisis Parameter Produk')

    # Membuat Tab untuk navigasi agar tidak berantakan
    tab1, tab2 = st.tabs(["🏠 Tabel Keseluruhan", "🔍 Analisis Detail per Parameter"])

    with tab1:
        st.subheader("Master Data (Raw Scores)")
        st.dataframe(master_long_df, use_container_width=True)
        
        st.divider()
        
        st.subheader("Norm Table (Summary Percentile)")
        st.dataframe(percentile_norm, use_container_width=True)

    with tab2:
        # Sidebar Filter
        st.sidebar.header('Filter Analisis')
        
        # Ambil daftar unik parameter
        params_list = sorted(percentile_norm['parameter_clean'].unique())
        selected_param = st.sidebar.selectbox('Pilih Parameter:', params_list)
        
        # Filter skala berdasarkan parameter yang dipilih
        relevant_scales = sorted(percentile_norm[percentile_norm['parameter_clean'] == selected_param]['scale'].unique())
        selected_scale = st.sidebar.selectbox('Pilih Skala:', relevant_scales)

        # Filter Data berdasarkan pilihan user
        row = percentile_norm[(percentile_norm['parameter_clean'] == selected_param) & (percentile_norm['scale'] == selected_scale)]
        raw_data = master_long_df[(master_long_df['parameter_clean'] == selected_param) & (master_long_df['scale'] == selected_scale)]

        if not row.empty:
            col1, col2 = st.columns([1, 2])

            with col1:
                st.subheader(f'Summary: {selected_param}')
                st.metric('Top 25% Mean', row['top25_mean_score'].values[0])
                st.metric('Mid 50% Mean', row['mid50_mean_score'].values[0])
                st.metric('Bot 25% Mean', row['bot25_mean_score'].values[0])
                
                st.write("Detail Metrik:")
                st.table(row[['top25_tb', 'top25_t2b', 'top25_t3b']].T)

            with col2:
                fig, ax = plt.subplots(1, 2, figsize=(12, 5))
                
                # Plot 1: Bar Chart
                means = [row['top25_mean_score'].values[0], row['mid50_mean_score'].values[0], row['bot25_mean_score'].values[0]]
                labels = ['Top 25%', 'Mid 50%', 'Bot 25%']
                sns.barplot(x=labels, y=means, ax=ax[0], palette='coolwarm', hue=labels, legend=False)
                ax[0].set_title('Mean Score Comparison')
                ax[0].set_ylim(0, selected_scale + 0.5)

                # Plot 2: Distribusi
                sns.histplot(raw_data['score'], bins=int(selected_scale), kde=True, ax=ax[1], color='skyblue')
                ax[1].set_title(f'Raw Score Distribution (n={len(raw_data)})')
                
                st.pyplot(fig)
        else:
            st.warning('Kombinasi parameter dan skala tidak ditemukan.')
else:
    st.warning('Aplikasi menunggu file data diupload ke GitHub.')
