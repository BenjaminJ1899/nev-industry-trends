import pandas as pd, os, sys

data_dir = r'e:\SQL-xuexi\新能源汽车有关数据'
out_file = os.path.join(data_dir, 'explore_results.txt')

with open(out_file, 'w', encoding='utf-8') as out:
    # File 3: NEV overall production/sales
    f = os.path.join(data_dir, '3新能源汽车总体产销(201812-2022 10月度数据).xlsx')
    df = pd.read_excel(f, engine='openpyxl')

    out.write(f'=== FILE 3: 新能源汽车总体产销 ===\n')
    out.write(f'Shape: {df.shape}\n')
    col_names = ['序号','车型大类','车型细类','燃料类型','日期'] + [f'col_{i}' for i in range(5,13)]
    out.write(f'Columns (inferred): {col_names}\n\n')

    # Drop header rows (NaN in date)
    df_clean = df.dropna(subset=[df.columns[4]]).copy()
    df_clean[df.columns[4]] = pd.to_datetime(df_clean[df.columns[4]])
    out.write(f'Clean rows: {len(df_clean)}\n')
    out.write(f'Date range: {df_clean[df.columns[4]].min()} to {df_clean[df.columns[4]].max()}\n')
    out.write(f'车型大类 unique: {sorted(df_clean[df.columns[1]].dropna().unique())}\n')
    out.write(f'燃料类型 unique: {sorted(df_clean[df.columns[3]].dropna().unique())}\n')

    # Overall total rows (总计, 总计, 总计)
    total_rows = df_clean[(df_clean[df.columns[1]] == '总计') & (df_clean[df.columns[2]] == '总计') & (df_clean[df.columns[3]] == '总计')]
    out.write(f'\nOverall total rows (总计x3): {len(total_rows)}\n')
    out.write(f'Last 5 months of overall data:\n')
    for _, row in total_rows.tail(5).iterrows():
        out.write(f'  {row[df.columns[4]].strftime("%Y-%m")} | 产量:{row[df.columns[5]]} | 产量同比:{row[df.columns[6]]}% | 销量:{row[df.columns[9]]} | 销量同比:{row[df.columns[10]]}%\n')

    # File 4: Payment data
    out.write(f'\n\n=== FILE 4: 支付交易数据 ===\n')
    f4 = os.path.join(data_dir, '4支付交易数据（周，2021 01 03-2023 01 22，蔚来，理想，小鹏，比亚迪，特斯拉）.xls')
    try:
        df4 = pd.read_excel(f4)
        out.write(f'Shape: {df4.shape}\n')
        out.write(f'Columns: {list(df4.columns)}\n')
        out.write(f'Head:\n{df4.head(8).to_string()}\n')
    except Exception as e:
        out.write(f'ERROR: {e}\n')

    # File 9: Global EV market share
    out.write(f'\n\n=== FILE 9: 全球电动汽车市场份额 ===\n')
    f9 = os.path.join(data_dir, '9全球电动汽车市场份额（20个国家，2005-2021）.xls')
    try:
        df9 = pd.read_excel(f9)
        out.write(f'Shape: {df9.shape}\n')
        out.write(f'Columns: {list(df9.columns)}\n')
        out.write(f'Head:\n{df9.head(10).to_string()}\n')
    except Exception as e:
        out.write(f'ERROR: {e}\n')

    # File 2: NEV by manufacturer
    out.write(f'\n\n=== FILE 2: 新能源汽车分厂商产销 ===\n')
    f2 = os.path.join(data_dir, '2新能源汽车分厂商产销(207家厂商，201812-2022 10月度数据).xlsx')
    try:
        df2 = pd.read_excel(f2, engine='openpyxl')
        out.write(f'Shape: {df2.shape}\n')
        out.write(f'Columns: {list(df2.columns)}\n')
        out.write(f'厂商数: {df2.iloc[:,1].nunique()}\n')
        out.write(f'First 8 rows:\n{df2.head(8).to_string()}\n')
    except Exception as e:
        out.write(f'ERROR: {e}\n')

print(f'Results written to: {out_file}')
print('Done!')
