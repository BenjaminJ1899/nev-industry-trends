import pandas as pd, numpy as np, os, sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

DATA_DIR = r'e:\SQL-xuexi\新能源汽车有关数据'
OUT_DIR = DATA_DIR

# ============================================================
# 1. NEV OVERALL PRODUCTION & SALES TREND
# ============================================================
print("=" * 60)
print("1. NEV 产销趋势 (2018-2022)")
print("=" * 60)

f3 = os.path.join(DATA_DIR, '3新能源汽车总体产销(201812-2022 10月度数据).xlsx')
df3 = pd.read_excel(f3, engine='openpyxl')
df3 = df3.dropna(subset=[df3.columns[4]]).copy()
df3[df3.columns[4]] = pd.to_datetime(df3[df3.columns[4]])

# Filter: overall total (乘用车+商用车, 总计)
total = df3[(df3.iloc[:,1] == '总计') & (df3.iloc[:,2] == '总计') & (df3.iloc[:,3] == '总计')].copy()
total = total.sort_values(df3.columns[4])

dates = total[total.columns[4]]
production = total[total.columns[5]].astype(float) / 10000  # 万辆
sales = total[total.columns[9]].astype(float) / 10000       # 万辆
prod_yoy = total[total.columns[6]].astype(float)
sales_yoy = total[total.columns[10]].astype(float)

print(f'  时间跨度: {dates.min().strftime("%Y-%m")} ~ {dates.max().strftime("%Y-%m")}')
print(f'  月产量: {production.iloc[0]:.1f}万 -> {production.iloc[-1]:.1f}万辆')
print(f'  月销量: {sales.iloc[0]:.1f}万 -> {sales.iloc[-1]:.1f}万辆')
print(f'  最高月产量: {production.max():.1f}万辆 ({dates.iloc[production.argmax()].strftime("%Y-%m")})')

# BEV vs PHEV
bev = df3[(df3.iloc[:,1] == '总计') & (df3.iloc[:,2] == '总计') & (df3.iloc[:,3] == '纯电动')].copy()
phev = df3[(df3.iloc[:,1] == '总计') & (df3.iloc[:,2] == '总计') & (df3.iloc[:,3] == '插电式混合动力')].copy()
bev = bev.sort_values(df3.columns[4])
phev = phev.sort_values(df3.columns[4])

bev_sales = bev[bev.columns[9]].astype(float) / 10000
phev_sales = phev[phev.columns[9]].astype(float) / 10000
bev_dates = bev[bev.columns[4]]
phev_dates = phev[phev.columns[4]]

print(f'  BEV 最新月销量: {bev_sales.iloc[-1]:.1f}万辆')
print(f'  PHEV 最新月销量: {phev_sales.iloc[-1]:.1f}万辆')

# Chart: Production & Sales trend
fig, axes = plt.subplots(1, 2, figsize=(14, 5))

axes[0].plot(dates, production, 'o-', color='#4C72B0', label='Production', markersize=3, linewidth=1.5)
axes[0].plot(dates, sales, 's-', color='#C44E52', label='Sales', markersize=3, linewidth=1.5)
axes[0].set_title('China NEV Monthly Production & Sales', fontsize=13, fontweight='bold')
axes[0].set_ylabel('10k units', fontsize=11)
axes[0].legend()
axes[0].grid(True, alpha=0.3)

axes[1].plot(bev_dates, bev_sales, 'o-', color='#55A868', label='BEV', markersize=3, linewidth=1.5)
axes[1].plot(phev_dates, phev_sales, 's-', color='#DD8452', label='PHEV', markersize=3, linewidth=1.5)
axes[1].set_title('BEV vs PHEV Monthly Sales', fontsize=13, fontweight='bold')
axes[1].set_ylabel('10k units', fontsize=11)
axes[1].legend()
axes[1].grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_nev_trend.png'), dpi=150)
plt.close()
print('  -> fig_nev_trend.png')

# ============================================================
# 2. TOP MANUFACTURERS
# ============================================================
print("\n" + "=" * 60)
print("2. 品牌竞争格局")
print("=" * 60)

f2 = os.path.join(DATA_DIR, '2新能源汽车分厂商产销(207家厂商，201812-2022 10月度数据).xlsx')
df2 = pd.read_excel(f2, engine='openpyxl')
df2 = df2.dropna(subset=[df2.columns[5]]).copy()
df2[df2.columns[5]] = pd.to_datetime(df2[df2.columns[5]])

# Filter: 总计 rows (overall for each manufacturer)
mfr = df2[(df2.iloc[:,2] == '总计') & (df2.iloc[:,3] == '总计') & (df2.iloc[:,4] == '总计')].copy()
mfr['sales_monthly'] = mfr[mfr.columns[10]].astype(float)

# Get latest month data
latest_date = mfr[mfr.columns[5]].max()
latest = mfr[mfr[mfr.columns[5]] == latest_date].copy()
latest = latest.sort_values('sales_monthly', ascending=False)

print(f'  最新月份: {latest_date.strftime("%Y-%m")}')
print(f'  Top 10 厂商当月销量:')
top10 = latest.head(10)
for i, (_, row) in enumerate(top10.iterrows()):
    name = str(row[df2.columns[1]])[:20]
    sales_m = row['sales_monthly']
    print(f'    {i+1}. {name:>20}: {sales_m:>10,.0f} 辆')

# Top 5 trend over time
top5_names = latest.head(5)[df2.columns[1]].tolist()
top5_data = {}
for name in top5_names:
    brand = mfr[mfr[df2.columns[1]] == name].copy()
    brand = brand.sort_values(df2.columns[5])
    top5_data[name] = {
        'dates': brand[brand.columns[5]],
        'sales': brand[brand.columns[10]].astype(float) / 10000
    }

fig, ax = plt.subplots(figsize=(12, 6))
colors = ['#4C72B0', '#C44E52', '#55A868', '#DD8452', '#937860']
for (name, data), c in zip(top5_data.items(), colors):
    ax.plot(data['dates'], data['sales'], 'o-', label=str(name)[:20], color=c, markersize=2, linewidth=1.5)
ax.set_title(f'Top 5 NEV Manufacturers Monthly Sales', fontsize=14, fontweight='bold')
ax.set_ylabel('10k units', fontsize=11)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_top5_brands.png'), dpi=150)
plt.close()
print('  -> fig_top5_brands.png')

# ============================================================
# 3. GLOBAL EV MARKET SHARE
# ============================================================
print("\n" + "=" * 60)
print("3. 全球电动汽车市场份额")
print("=" * 60)

f9 = os.path.join(DATA_DIR, '9全球电动汽车市场份额（20个国家，2005-2021）.xls')
df9 = pd.read_excel(f9)

# Column names are in row 0 (e.g. '市场份额_电动汽车_中国')
# Metadata in rows 1-4, data starts from row 5
country_cols_raw = list(df9.columns)
col_names = ['date'] + [str(df9.iloc[0, i]) for i in range(1, len(country_cols_raw))]
data_rows = df9.iloc[5:].copy()
data_rows = data_rows.reset_index(drop=True)
data_rows.columns = col_names
data_rows = data_rows.dropna(subset=['date'])
data_rows = data_rows.sort_values('date')

# Map country names to columns
col_map = {}
for c in ['中国', '挪威', '瑞典', '荷兰', '德国', '英国', '法国', '美国', '日本', '韩国']:
    for col in col_names:
        if c in col:
            col_map[c] = col
            break

print('  各国最新(2021)市场份额:')
for c in ['挪威', '中国', '瑞典', '荷兰', '德国', '英国', '法国', '美国', '韩国', '日本']:
    if c in col_map:
        try:
            latest_val = float(data_rows[col_map[c]].iloc[-1])
            print(f'    {c}: {latest_val:.1f}%')
        except:
            pass

# Chart: Key countries trend
fig, ax = plt.subplots(figsize=(12, 6))
plot_countries = ['中国', '挪威', '瑞典', '德国', '英国', '美国', '日本']
colors_ct = ['#C44E52', '#4C72B0', '#55A868', '#DD8452', '#937860', '#8C8C8C', '#E8A735']
for ctry, clr in zip(plot_countries, colors_ct):
    if ctry in col_map:
        vals = pd.to_numeric(data_rows[col_map[ctry]], errors='coerce')
        dts = data_rows['date']
        mask = vals.notna()
        ax.plot(dts[mask], vals[mask], 'o-', label=ctry, color=clr, markersize=3, linewidth=1.5)
ax.set_title('EV Market Share by Country (2005-2021)', fontsize=14, fontweight='bold')
ax.set_ylabel('% of new car sales', fontsize=11)
ax.legend(fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(OUT_DIR, 'fig_global_ev_share.png'), dpi=150)
plt.close()
print('  -> fig_global_ev_share.png')

# ============================================================
# 4. MANUFACTURER CONCENTRATION
# ============================================================
print("\n" + "=" * 60)
print("4. 市场集中度")
print("=" * 60)

latest_sorted = latest.sort_values('sales_monthly', ascending=False)
total_sales = latest_sorted['sales_monthly'].sum()
top3 = latest_sorted.head(3)['sales_monthly'].sum()
top5 = latest_sorted.head(5)['sales_monthly'].sum()
top10 = latest_sorted.head(10)['sales_monthly'].sum()

print(f'  CR3: {top3/total_sales*100:.1f}%')
print(f'  CR5: {top5/total_sales*100:.1f}%')
print(f'  CR10: {top10/total_sales*100:.1f}%')
print(f'  活跃厂商数: {len(latest_sorted[latest_sorted["sales_monthly"] > 0])}')

# ============================================================
# 5. YEAR-OVER-YEAR GROWTH
# ============================================================
print("\n" + "=" * 60)
print("5. 年度增长")
print("=" * 60)

total['year'] = total[total.columns[4]].dt.year
yearly = total.groupby('year').agg(
    total_production=(total.columns[5], lambda x: pd.to_numeric(x, errors='coerce').sum()),
    total_sales=(total.columns[9], lambda x: pd.to_numeric(x, errors='coerce').sum()),
    months=('year', 'count')
)
yearly['prod_growth'] = yearly['total_production'].pct_change() * 100
yearly['sales_growth'] = yearly['total_sales'].pct_change() * 100

for yr, row in yearly.iterrows():
    is_full = row['months'] >= 10  # 10+ months = basically full year
    prod_str = f'{row["total_production"]/10000:>8.1f}万辆'
    sales_str = f'{row["total_sales"]/10000:>8.1f}万辆'
    if is_full and yr > 2018:
        growth_str = f'{row["sales_growth"]:>+6.1f}%'
    else:
        growth_str = '   — (不足12个月)'
    note = ''
    if yr == 2018:
        note = ' [仅12月]'
    elif yr == 2022:
        note = ' [1-10月]'
    print(f'  {int(yr)}{note}: 产量={prod_str}  销量={sales_str}  销量增速={growth_str}')

print("\nDone! Charts saved.")
