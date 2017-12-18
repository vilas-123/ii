from __future__ import print_function
import httplib2
import os
import time
import json
import traceback
import pandas as pd
import common_object as Common
import uuid
from apiclient.http import MediaFileUpload
gen_uuid = lambda:str(uuid.uuid4())

def dataFrameToExcelFile(finance_graph_data,xlsx_file_name):
    print("------------Genrating Finance ExcelFile")
    writer = pd.ExcelWriter(xlsx_file_name, engine='xlsxwriter')
    for key,graph_data in finance_graph_data.items():
        graph_dict = dict()
        if key in ["yearly","quarterly"]:
            for index, data_list in graph_data.items():
                each_dict = dict()
                for each in data_list:
                    for i,v in each.items():
                        if i != 'text':each_dict.update({i:float(v)})
                graph_dict.update({index:each_dict})
        
        if key =='country_pie_dict':
            for each in graph_data:
                revenue = each.get("revenue",'')
                country_name = each.get("country_name",'')
                if revenue: graph_dict.update({country_name: { "revenue" : int(revenue)}})
        
        df = pd.DataFrame(graph_dict)        
        if key =='country_pie_dict': df = df.transpose()
        # print (json.dumps(graph_data,indent=2))
        # print (df.dtypes)        
        df.to_excel(writer, sheet_name=key)
    writer.save()    
    return xlsx_file_name

def financeCharts(service_sheet,spreadsheetId):
    print("------------Adding charts to finance spreadsheet")
    response = service_sheet.spreadsheets().get(spreadsheetId=spreadsheetId).execute()
    sheets = response.get('sheets')
    sheets_dict = dict()
    for each in sheets:
        sheets_dict.update({each['properties']['title']:each['properties']['sheetId']})        
    # print(sheets_dict)
    
    result = {"spreadsheetId":spreadsheetId}
    requests = list()
    for key,sourceSheetId in sheets_dict.items():
        chartsheetId = hash(str(uuid.uuid1())) % 1000000        
        if key in ['yearly','quarterly']:
            requests.append({
                "addChart": {
                  "chart": {
                    "spec": {
                      "title": key.title(),
                      "basicChart": {
                        "chartType": "LINE",
                        "lineSmoothing": False,
                        "legendPosition": "RIGHT_LEGEND",
                        "axis": [{"position": "BOTTOM_AXIS","title": "Years"}],
                        "domains": [{"domain": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 0,"endColumnIndex": 1}]}}}],
                        "series": [
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 1,"endColumnIndex": 2}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 2,"endColumnIndex": 3}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 3,"endColumnIndex": 4}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 4,"endColumnIndex": 5}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6,"startColumnIndex": 5,"endColumnIndex": 6}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6, "startColumnIndex": 6,"endColumnIndex": 7}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 6, "startColumnIndex": 7,"endColumnIndex": 8}]}},
                            "targetAxis": "LEFT_AXIS"
                          }
                        ],
                        "headerCount": 1,
                        "compareMode":"DATUM"
                      }
                    },
                    "position": {"sheetId":chartsheetId}
                  }
                }
            })        
        if key =='country_pie_dict':            
            requests.append({
                "addChart": {
                  "chart": {
                    "spec": {
                      "title": "Revenue By Country",
                      "pieChart": {
                        "legendPosition": "LABELED_LEGEND",
                        "threeDimensional": True,
                        # "pieHole": 0.25,
                        "domain": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 35,"startColumnIndex": 0,"endColumnIndex": 1}]}},
                        "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 35,"startColumnIndex": 1,"endColumnIndex": 2}]}}}
                    },
                    "position": {"sheetId":chartsheetId}
                  }
                }
            })
        
    # print (requests)             
    body = {'requests': requests}
    response = service_sheet.spreadsheets().batchUpdate(spreadsheetId=spreadsheetId,body=body).execute()
    
    request = service_sheet.spreadsheets().getByDataFilter(spreadsheetId=spreadsheetId, body={'data_filters': [],'include_grid_data': False})
    response = request.execute()
    sheets = response.get('sheets')
    for each in sheets:
        if each.get('charts',{}):
            k =(each["charts"][0]["spec"]["title"]).lower()
            if k == 'revenue by country': k = "revenue"
            result.update({k:each["charts"][0]["chartId"]})       
              
    print ("Request-",len(requests)+2)     
    return result

def addFinancDataToSlide(service_slides,lineChart,insights,requests,background_image,insertionIndex,sourcelink,content_background_image):
    # import pdb;pdb.set_trace()
    line_chart_ids=[]
    if lineChart.get('yearly','') : line_chart_ids.append(lineChart.get('yearly',''))
    if lineChart.get('quarterly','') : line_chart_ids.append(lineChart.get('quarterly',''))
    country_pie_id = lineChart.get('revenue','')
    
    if line_chart_ids or country_pie_id or insights:
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'Financial Overview'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        
    if line_chart_ids:            
        insertionIndex += 1
        full_width_flag = False
        if len(line_chart_ids) == 1:
            size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}}
            transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
            full_width_flag = True
            
        slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
        requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)        
        
        for index,each in enumerate(line_chart_ids):
            if not full_width_flag:
                size = {'width': {'magnitude': 335,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'} }                    
                if index == 0 : transform= {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT' }
                if index == 1 : transform= {'scaleX': 1, 'scaleY': 1,'translateX': 364,'translateY': 89, 'unit': 'PT'}
            requests.append({
                'createSheetsChart': {
                    'spreadsheetId': lineChart.get("spreadsheetId"),
                    'chartId': str(each),
                    'linkingMode': 'LINKED',
                    'elementProperties': {
                        'pageObjectId': slideId2,
                        'size': size,
                        'transform':transform 
                    }
                }})
        
        requests = Common.addAOV(requests,gen_uuid(),slideId2)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
    
    if country_pie_id or insights:
        insertionIndex += 1
        full_width_flag = False
        if country_pie_id and insights:
             size = {'width': {'magnitude': 335,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'} } 
        else:
            size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}}
            transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
            full_width_flag = True
            
        slideId3,slide_titleId3,slide_bodyId3 = gen_uuid(),gen_uuid(),gen_uuid()
        requests = Common.addContentSlide(requests,slideId3,slide_titleId3,slide_bodyId3,insertionIndex,title,content_background_image)
        
        insights = Common.dataRowByWordLimit(insights,word_limit=700)
        if insights:
            if not full_width_flag : transform = {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT' }
            
            rows = len(insights)+1
            tableId_1 = gen_uuid()
            requests.append({'createTable': {
                    'objectId': tableId_1,
                    'elementProperties': {'pageObjectId': slideId3,'size': size, 'transform': transform},
                    'rows': rows,
                    'columns': 1
                }})              
            requests.append({'insertText': {'objectId': tableId_1,'cellLocation': {'rowIndex': 0,'columnIndex': 0},'text': 'INSIGHTS','insertionIndex': 0}})      
            requests.append({'updateTableCellProperties': {
                    'objectId': tableId_1,
                    'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor':  {"red": 0.27,"green": 0.51,"blue": 0.71}}}}},
                    'fields': 'tableCellBackgroundFill.solidFill.color'
                }})         
            requests.append({
                    'updateTableRowProperties': {
                        'objectId': tableId_1,
                        'rowIndices': 0,
                        'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                        'fields': 'minRowHeight',
                    }
            })
            requests.append({'updateTextStyle': {
                    'objectId': tableId_1,
                    'cellLocation': {'rowIndex': 0,'columnIndex': 0},
                    'style': {
                        'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                        'bold': True,
                        'fontSize': {'magnitude': 10,'unit': 'PT'}
                    },
                    'textRange': {'type': 'ALL'},
                    'fields': 'foregroundColor,fontSize'
                }})
            
            for index,key in enumerate(insights):
                r = index + 1
                requests.append({
                    'updateTableCellProperties': {
                        'objectId': tableId_1,
                        'tableRange': {'location': {'rowIndex':r,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                        'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                        'fields': 'tableCellBackgroundFill.solidFill.color'
                    }}) 
                requests.append({'insertText': {'objectId': tableId_1,'cellLocation': {'rowIndex': r,'columnIndex': 0},'text': key.title(),'insertionIndex': 0}})
                requests.append({
                    'updateTextStyle': {
                        'objectId' : tableId_1,
                        'cellLocation': {'rowIndex': r,'columnIndex': 0},
                        'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
                        'fields': 'fontSize'
                    }})
                requests.append({
                        'updateTableRowProperties': {
                            'objectId': tableId_1,
                            'rowIndices': r,
                            'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                            'fields': 'minRowHeight',
                        }
                    })
                        
        if country_pie_id:
            if not full_width_flag :transform = {'scaleX': 1, 'scaleY': 1,'translateX': 364,'translateY': 89, 'unit': 'PT'}
            
            requests.append({
                'createSheetsChart': {
                    'spreadsheetId': lineChart.get("spreadsheetId"),
                    'chartId': str(country_pie_id),
                    'linkingMode': 'LINKED',
                    'elementProperties': {
                        'pageObjectId': slideId3,
                        'size': size,
                        'transform':transform 
                    }
                }
            })

        requests = Common.addAOV(requests,gen_uuid(),slideId3)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId3,sourcelink)
        
    return requests
           
def main(service_sheet,service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,file_path,content_background_image):
    # print('......Adding Finance Slide to presentation with ID: {0}'.format(presentationId))    
    print('------------Adding Finance Slide')
    if data and service_sheet and service_drive and service_slides and presentationId :
        company_name,company_id = data.get('company_name','').replace(" ", "_"),data.get('company_id','')
        
        finance_graph_data = dict()    
        if data.get('yearly',{}): finance_graph_data.update({'yearly':data.get('yearly',{})})
        if data.get('quarterly',{}): finance_graph_data.update({'quarterly':data.get('quarterly',{})})
        if data.get('country_pie_dict',{}): finance_graph_data.update({'country_pie_dict':data.get('country_pie_dict',{})})
        insights = data.get('insights',{})
        insights = insights.get('insights',[])
        
        xlsx_file_name = dataFrameToExcelFile(finance_graph_data,file_path)
        
        if xlsx_file_name:
            try:
                file_metadata = {'name': 'financeChart_'+company_name,'mimeType': 'application/vnd.google-apps.spreadsheet'}
                media = MediaFileUpload(xlsx_file_name,resumable=True)
                response = service_drive.files().create(body=file_metadata,media_body=media,fields='id').execute()
                if response :     
                    spreadsheetId = response.get('id')
                    print ('------------Uploaded Finance Spreadsheet with File ID: %s' % spreadsheetId)
                    print('Request- 1')
                    lineChart = financeCharts(service_sheet,spreadsheetId)            
            except errors.HttpError, error:
                print ('An error occurred: %s' % error)
                print (traceback.format_exc())
                        
        if (lineChart or insights or country_pie_dict) and presentationId: 
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')                       
            # import pdb; pdb.set_trace()
            requests = addFinancDataToSlide(service_slides,lineChart,insights,requests,background_image,insertionIndex,sourcelink,content_background_image)
    
    return requests
    