"""Export clean CSV files for Power BI import."""
import pandas as pd, os

DATA_DIR = r'e:\SQL-xuexi\新能源汽车有关数据'
OUT_DIR = os.path.join(DATA_DIR, 'powerbi_data')
os.makedirs(OUT_DIR, exist_ok=True)

# ============================================================
# 1. NEV Monthly Production/Sales (File 3)
# ============================================================
print("1. Exporting NEV monthly totals...")
f3 = os.path.join(DATA_DIR, '3新能源汽车总体产销(201812-2022 10月度数据).xlsx')
df3 = pd.read_excel(f3, engine='openpyxl')
df3 = df3.dropna(subset=[df3.columns[4]]).copy()
df3[df3.columns[4]] = pd.to_datetime(df3[df3.columns[4]])

# Get all combinations: 乘用车/商用车 x BEV/PHEV/燃料电池/总计
rows = []
for _, row in df3.iterrows():
    rows.append({
        'Date': row[df3.columns[4]],
        'VehicleClass': row[df3.columns[1]],    # 乘用车/商用车/总计
        'VehicleSubClass': row[df3.columns[2]],  # 基本型乘用车/总计 etc
        'FuelType': row[df3.columns[3]],         # 纯电动/插电式混合动力/燃料电池/总计
        'Production': pd.to_numeric(row[df3.columns[5]], errors='coerce'),
        'ProductionYoY': pd.to_numeric(row[df3.columns[6]], errors='coerce'),
        'ProductionCumulative': pd.to_numeric(row[df3.columns[7]], errors='coerce'),
        'ProductionCumulativeYoY': pd.to_numeric(row[df3.columns[8]], errors='coerce'),
        'Sales': pd.to_numeric(row[df3.columns[9]], errors='coerce'),
        'SalesYoY': pd.to_numeric(row[df3.columns[10]], errors='coerce'),
        'SalesCumulative': pd.to_numeric(row[df3.columns[11]], errors='coerce'),
        'SalesCumulativeYoY': pd.to_numeric(row[df3.columns[12]], errors='coerce'),
    })

nev_monthly = pd.DataFrame(rows).dropna(subset=['Date'])
nev_monthly.to_csv(os.path.join(OUT_DIR, 'nev_monthly.csv'), index=False, encoding='utf-8-sig')
print(f'  -> nev_monthly.csv ({len(nev_monthly)} rows)')

# ============================================================
# 2. Top 20 Manufacturers Monthly Sales (File 2)
# ============================================================
print("2. Exporting top manufacturers...")
f2 = os.path.join(DATA_DIR, '2新能源汽车分厂商产销(207家厂商，201812-2022 10月度数据).xlsx')
df2 = pd.read_excel(f2, engine='openpyxl')
df2 = df2.dropna(subset=[df2.columns[5]]).copy()
df2[df2.columns[5]] = pd.to_datetime(df2[df2.columns[5]])

# Filter: 总计 rows per manufacturer
mfr = df2[(df2.iloc[:,2] == '总计') & (df2.iloc[:,3] == '总计') & (df2.iloc[:,4] == '总计')].copy()
mfr['Sales'] = mfr[mfr.columns[10]].astype(float)
mfr['Production'] = mfr[mfr.columns[6]].astype(float)
mfr['Date'] = mfr[mfr.columns[5]]
mfr['Manufacturer'] = mfr[df2.columns[1]]

# Get top 20 by latest month sales
latest = mfr[mfr['Date'] == mfr['Date'].max()]
top20 = latest.nlargest(20, 'Sales')['Manufacturer'].tolist()

mfr_top20 = mfr[mfr['Manufacturer'].isin(top20)][['Date', 'Manufacturer', 'Production', 'Sales']]
mfr_top20.to_csv(os.path.join(OUT_DIR, 'mfr_top20_monthly.csv'), index=False, encoding='utf-8-sig')
print(f'  -> mfr_top20_monthly.csv ({len(mfr_top20)} rows, {len(top20)} manufacturers)')

# ============================================================
# 3. Global EV Market Share (File 9)
# ============================================================
print("3. Exporting global EV share...")
f9 = os.path.join(DATA_DIR, '9全球电动汽车市场份额（20个国家，2005-2021）.xls')
df9 = pd.read_excel(f9)

# Row 0 = column names, rows 1-4 = metadata, data from row 5
col_names = ['Date'] + [str(df9.iloc[0, i]) for i in range(1, len(df9.columns))]
data = df9.iloc[5:].copy()
data.columns = col_names
data = data.dropna(subset=['Date'])

# Melt: wide -> long
id_vars = ['Date']
value_vars = [c for c in col_names[1:] if '电动汽车' in c]
melted = data.melt(id_vars=id_vars, value_vars=value_vars, var_name='Country', value_name='EVShare')
melted['EVShare'] = pd.to_numeric(melted['EVShare'], errors='coerce')
melted['Date'] = pd.to_datetime(melted['Date'], errors='coerce')
melted = melted.dropna(subset=['Date', 'EVShare'])

# Extract country name from column name (e.g. '市场份额_电动汽车_中国' -> '中国')
melted['Country'] = melted['Country'].str.extract(r'_(.+)$')
melted.to_csv(os.path.join(OUT_DIR, 'global_ev_share.csv'), index=False, encoding='utf-8-sig')
print(f'  -> global_ev_share.csv ({len(melted)} rows, {melted["Country"].nunique()} countries)')

# ============================================================
# 4. Date dimension table
# ============================================================
print("4. Creating date dimension...")
dates = pd.date_range('2018-01-01', '2022-12-31', freq='MS')
date_dim = pd.DataFrame({
    'Date': dates,
    'Year': dates.year,
    'Month': dates.month,
    'MonthName': dates.month_name(),
    'Quarter': dates.quarter,
    'YearMonth': dates.strftime('%Y-%m'),
})
date_dim.to_csv(os.path.join(OUT_DIR, 'date_dim.csv'), index=False, encoding='utf-8-sig')
print(f'  -> date_dim.csv ({len(date_dim)} rows)')

print(f'\nDone! All files in: {OUT_DIR}')
print('Import these 4 CSV files into Power BI Desktop.')
