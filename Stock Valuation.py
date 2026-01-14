import FinanceDataReader as fdr

start,end = '2025-09-01', '2025-12-31'
hmc = fdr.DataReader('005380', start, end)
kia = fdr.DataReader('000270',start,end)

import pandas as pd 
data = {}
data['HMC'] = hmc.Close
data['KIA'] = kia.Close

price=pd.DataFrame(data)
price.plot(secondary_y='HMC', figsize=(12,6), grid=True)

import matplotlib.pyplot as plt  # 1. 화면 출력용 라이브러리 불러오기

# (이미 plot 명령은 하셨으니, 바로 아래 명령어를 입력하세요)
plt.show()

import OpenDartReader

api_key = '6d20650681bd141b2d3423f789fcc9d1d02bbcb4'
dart = OpenDartReader(api_key)

# 임원ㆍ주요주주 소유보고 (종목코드, 종목명, 고유번호 모두 지정 가능)
reports = dart.major_shareholders_exec('005380') # 현대차(005380)
reports

reports = reports.query("rcept_dt >= '2025-06-01'")
reports

reports.query("rcept_dt >= '2025-06-01'")['repror'].value_counts().head(5)

dart.sub_docs('20260108000250', match='소유상황')

print(reports[['rcept_dt','repror','rcept_no']].tail())
# 특정 보고서의 소유상황 세부내역 확인

subdocs = dart.sub_docs('20260108000250', match='소유상황')

print(subdocs.iloc[0].title)
print(subdocs.iloc[0].url)

import pandas as pd

dfs = pd.read_html(subdocs.iloc[5].url)
dfs[-1]

dfs[-1].iloc[0,0] # 보고사유
dfs[-1].iloc[0,1] # 변동일
dfs[-1].iloc[0,2] # 특정증권등의종류
dfs[-1].iloc[0,4] # 증감

reports.query("rcept_dt == '2026-01-08'")

import pandas as pd

data = []
for ix, row in reports.query("rcept_dt == '2026-01-08'").iterrows():
    subdocs = dart.sub_docs(row['rcept_no'], match='소유상황')
    dfs = pd.read_html(subdocs.iloc[0].url)
    data_row = [row['repror'], row['isu_exctv_ofcps'], dfs[-1].iloc[0,0], dfs[-1].iloc[0,1], dfs[-1].iloc[0,2], dfs[-1].iloc[0,4]]
    print(data_row)
    data.append(data_row)

pd.DataFrame(data, columns=['보고자', '직책', '보고사유', '변동일', '종류', '증감'])

import pandas as pd

data = []

# 2025-06-01 ~  2026-01-08, 국민연금공단 제외
qry = "'2025-06-01' <= rcept_dt <= '2026-01-08' and repror != '국민연금공단'"
for ix, row in reports.query(qry).iterrows():
    subdocs = dart.sub_docs(row['rcept_no'], match='소유상황')
    dfs = pd.read_html(subdocs.iloc[0].url)
    df = dfs[-1]
    data_row = [row['repror'], row['isu_exctv_ofcps'], 
                df.iloc[0,0], df.iloc[0,1], df.iloc[0,2], df.iloc[0,4]]
    data.append(data_row)

cols = ['보고자', '직책', '보고사유', '변동일', '종류', '증감']
share_reports = pd.DataFrame(data, columns=cols)
share_reports['변동일'] = pd.to_datetime(share_reports['변동일'])
share_reports

merged = pd.merge(share_reports, hmc['Close'], left_on='변동일', right_on=hmc.index)
merged

merged['Amount'] = merged['증감'] * merged['Close']
merged


merged.groupby('보고사유')[['증감', 'Amount']].sum()