import json
import numpy as np
import openpyxl as px

W = px.load_workbook('Sharepoint_Files_With_Tags.xlsx')
p = W.get_sheet_by_name(name = 'Worksheet')

uptorowz = 1160
uptocolz = 141
rowz = {}
rowsName = []

content_tag = {}
for rowi, row in enumerate(p.iter_rows()):
    if rowi <= uptorowz:
        if rowi == 0:
            for ki, k in enumerate(row[:uptocolz]):
                val = k.internal_value
                if val.startswith("Content Tag"):
                    content_tag[val] = []
                rowsName.append(val)
        else:
            if rowi not in rowz:
                rowz[rowi] = {"values": {}}
            for ki, (k, head) in enumerate(zip(row[:uptocolz], rowsName)):
                val = k.internal_value
                if val is None:
                    val = ''
                if val:
                    if head.startswith("Content Tag") and val.lower() not in content_tag[head]:
                        content_tag[head].append(val.lower())
                if k.hyperlink:
                    rowz[rowi]["values"]["link"] = k.hyperlink.target
                rowz[rowi]["values"][head] = val

with open("content_tag.json", "w") as wf:
    json.dump(content_tag, wf, indent=4)

with open("sharepoint_excel.json", "w") as wf:
    json.dump(rowz, wf, indent=4)