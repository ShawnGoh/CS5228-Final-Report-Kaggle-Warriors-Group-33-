import requests
import geopandas as gpd
from shapely.geometry import Point
from concurrent.futures import ThreadPoolExecutor, as_completed
import pandas as pd

postal_codes = [f"{i:06d}" for i in range(10000, 999999)]

ONEMAP_ACCESS_TOKEN = "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo5MjAwLCJmb3JldmVyIjpmYWxzZSwiaXNzIjoiT25lTWFwIiwiaWF0IjoxNzU5MTM4NTcyLCJuYmYiOjE3NTkxMzg1NzIsImV4cCI6MTc1OTM5Nzc3MiwianRpIjoiYzNmZWMwNjItYTgxYi00MjdjLTllMWEtYTc5Zjc2NDY5NGM5In0.HrCBTdB_ohjw88rL62uybiUOHSEdXA5IBe0_C4lyJ27anV5gqh7CMZTRMBz05dow5iugnL2GklBssZvdjepwg4zcf7uetpQuUNJ_oGTPcNyBvqJIQ8WpmEbiwSN56eJ8ITyR-m_mKn8svNp8Bi5ksF8yT2TDPU7X-hJ9bKDVMqqd2hbWuWHG9tRI-VOkFWeBbgrFr9GxGYlJgHFoexw0oS1miBYQtokmnQrd43pMRxM_WZBHD1nO8Fgb_vnAiAlFhelczDkbt1E9026CklI98MUu3VqeD1ETzb9bGdvmKk9BLvN1uzii3qY-Xl6OWKVEGVfTqFMYsFe6GRhP4XogJQ"
    
def extractResultsIntoDF(address):
    url = f"https://www.onemap.gov.sg/api/common/elastic/search?searchVal={address}&returnGeom=Y&getAddrDetails=Y&pageNum=1"
    headers = {"Authorization": ONEMAP_ACCESS_TOKEN}
    try:    
        response = requests.get(url, headers=headers)
        results = response.json()["results"]
        if len(results)>0:
            print(results)
        return {"postal_code": address, "results": results}
    except Exception as e:
        print(f"Error getting from onemap: {address}")
        return {"POSTAL": address, "RESULTS": []}

output = []

workers = 20

with ThreadPoolExecutor(max_workers=workers) as executor:
    future_to_postal = {executor.submit(extractResultsIntoDF, postal): postal for postal in postal_codes}
    # As each task completes, collect the results
    for i, future in enumerate(as_completed(future_to_postal), 1):
        result = future.result()
        output.append(result)
        if i % 10 == 0:
            print(f"Processed {i} of {len(postal_codes)} postal codes")

df_postalCodes = pd.DataFrame(output)

# Save to CSV
df_postalCodes.to_csv("postal_code_geocode.csv", index=False)

print(df_postalCodes.head())