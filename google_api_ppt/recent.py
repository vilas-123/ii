from __future__ import print_function
import httplib2
import os
from apiclient.http import MediaFileUpload
from apiclient import discovery
from oauth2client import client
from oauth2client import tools
from oauth2client.file import Storage
import time
import collections
import json
import traceback
import pandas as pd
import common_object as Common
import uuid
import datetime
import json
import traceback
import xlsxwriter
import collections
import numpy as np
import itertools
gen_uuid = lambda:str(uuid.uuid4())

def intentCharts(service_sheet,spreadsheetId):
        print("------------Adding charts to finance spreadsheet")
        response = service_sheet.spreadsheets().get(spreadsheetId=spreadsheetId).execute()
        sheets = response.get('sheets')
        sheets_dict = dict()
        print (sheets)
        for each in sheets:
            sheets_dict.update({each['properties']['title']:each['properties']['sheetId']})
        # print(sheets_dict)
        result = {"spreadsheetId":spreadsheetId}
        requests = list()
        for key,sourceSheetId in sheets_dict.items():
            chartsheetId = hash(str(uuid.uuid1())) % 1000000
            requests.append({
                "addChart": {
                  "chart": {
                    "spec": {
                      "title": 'Weekly Intent Graph',
                      "basicChart": {
                        "chartType": "LINE",
                        "lineSmoothing": False,
                        "legendPosition": "RIGHT_LEGEND",
                        # "axis": [{"position": "LEFT_AXIS","title": "Engagement Point"}],
                        "domains": [{"domain": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 10,"startColumnIndex": 0,"endColumnIndex": 1}]}}}],
                        "series": [
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 10,"startColumnIndex": 1,"endColumnIndex": 2}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId":  sourceSheetId,"startRowIndex": 0,"endRowIndex":10,"startColumnIndex": 2,"endColumnIndex": 3}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 10,"startColumnIndex": 3,"endColumnIndex": 4}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                          {
                            "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 10,"startColumnIndex": 4,"endColumnIndex": 5}]}},
                            "targetAxis": "LEFT_AXIS"
                          },
                        ],
                        "headerCount": 1,
                        "compareMode":"DATUM"
                      }
                    },
                    "position": {"sheetId":chartsheetId}
                  }
                }
            })
        body = {'requests': requests}
        response = service_sheet.spreadsheets().batchUpdate(spreadsheetId=spreadsheetId,body=body).execute()

        request = service_sheet.spreadsheets().getByDataFilter(spreadsheetId=spreadsheetId, body={'data_filters': [],'include_grid_data': False})
        response = request.execute()
        sheets = response.get('sheets')
        for each in sheets:
            if each.get('charts',{}):
                k =(each["charts"][0]["spec"]["title"]).lower()
                result.update({k:each["charts"][0]["chartId"]})
        print ("Request-",len(requests)+1)
        return result

def chartData(service_drive,requests,data,chart_name):

        # chart_name = 'linechart.xlsx'
        workbook = xlsxwriter.Workbook(chart_name)
        worksheet = workbook.add_worksheet()
        chartsheet = workbook.add_chartsheet()
        bold = workbook.add_format({'bold': 1})
        headings = ['week']
        list1 = []
        first = data.keys()[0]
        for i, week in enumerate(d['week'] for d in data[first]):
            list1.append(week.encode('utf-8'))
        list2 = []
        col = []
        for k,v in data.items():
            headings.append(k.encode("utf-8"))
        for week in list1:
            row =1
            colum = 1
            len1=len(data)
            for k,v in data.items():
                for data_week, g in itertools.groupby(v, key=lambda x: x['week']):
                    if week == data_week:
                        worksheet.write_row(0, 0, headings)
                        worksheet.write_column(1,0,list1)
                        list2=[]
                        for data_dict in v:
                            for k,v1 in data_dict.items():
                                if k == "score":
                                    list2.append(v1)
                        worksheet.write_column(row,colum,list2)
                        colum += 1
        return chart_name

def addChartToSlide(service_slides,presentationId,lineChart,requests,background_image,insertionIndex,sourcelink,title,content_background_image):

        chart_id =lineChart.get('weekly intent graph','')
        if lineChart.get('weekly intent graph',''):
            size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':280,'unit': 'PT'}}
            transform = {'scaleX': 1,'scaleY': 1,'translateX': 1,'translateY': 89,'unit': 'PT'}
            # insertionIndex = +1
            slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
            requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
            requests.append({
                'createSheetsChart': {
                    'spreadsheetId': lineChart.get("spreadsheetId"),
                    'chartId': str(chart_id),
                    # 'linkingMode': 'LINKED',
                    'elementProperties': {
                        'pageObjectId': slideId2,
                        'size': size,
                        'transform':transform
                    }
                }})

            requests = Common.addAOV(requests,gen_uuid(),slideId2)
            if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
        return requests

def chunks(l, n):
         # For item i in a range that is a length of l,
         for i in range(0, len(l), n):
             # Create an index range for l of n items:
             yield l[i:i+n]

def chunks_by_rows(l,max_rows, min_rows):
        chunks1=list(chunks(l,max_rows))
        if len(chunks1)>1 and len(chunks1[-1]) < min_rows:
            chunks1[-2] = chunks1[-2] + chunks1[-1]
            chunks1.pop()
        return  chunks1

def addRecentDataToSlide(service_sheet,service_drive,service_slides,presentationId,recent_data,requests,background_image,insertionIndex,sourcelink,content_background_image,file_path):

        dev_data = collections.OrderedDict(sorted(recent_data.items()))
        intent_data = dev_data.get("intent_data_graph",{})
        if "intent_data_graph" in dev_data:del dev_data["intent_data_graph"]
        if intent_data or dev_data:
                now = datetime.datetime.now()
                year = now.year
                previous_date = now- datetime.timedelta(days=365)
                previous_year = previous_date.year
                slideId,slide_titleId = gen_uuid(),gen_uuid()
                title = 'Recent Development'
                requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        if intent_data:
                chart_name = chartData(service_drive,requests,intent_data,file_path)
                if chart_name:
                    try:    
                        file_metadata = {'name': 'Intent_data.xlsx','mimeType': 'application/vnd.google-apps.spreadsheet'}
                        media = MediaFileUpload(chart_name,resumable=True)
                        response = service_drive.files().create(body=file_metadata,media_body=media,fields='id').execute()
                        if response : 
                                spreadsheetId = response.get('id')
                                print ('------------Uploaded Recent Spreadsheet with File ID: %s' % spreadsheetId)
                                print('Request- 1')
                                lineChart = intentCharts(service_sheet,spreadsheetId)
                                if lineChart and presentationId:
                                    insertionIndex +=1
                                    requests = addChartToSlide(service_slides,presentationId,lineChart,requests,background_image,insertionIndex,sourcelink,title,content_background_image)
                    except errors.HttpError, error:
                        print ('An error occurred: %s' % error)
                        print (traceback.format_exc())
        if dev_data:
                for k,v in dev_data.items():
                        if k == str(year) or k == str(previous_year):
                                chunk_list = chunks_by_rows(v,6,5)
                                insertionIndex +=1
                                chunk_list = Common.chunklist_by_wordlimit(v,1400,6)
                                if len(chunk_list)>2:chunk_list = chunk_list[:3]
                                for val in chunk_list:
                                        slideId3,slide_titleId3,slide_bodyId3 = gen_uuid(),gen_uuid(),gen_uuid()
                                        requests = Common.addContentSlide(requests,slideId3,slide_titleId3,slide_bodyId3,insertionIndex,title,content_background_image)
                                        shapeId = gen_uuid()
                                        requests.append({
                                            'createShape': {
                                            'objectId': shapeId,
                                            'shapeType': 'TEXT_BOX',
                                            'elementProperties': {
                                                'pageObjectId': slideId3,
                                                'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':20,'unit': 'PT'}},
                                                'transform': {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
                                             }
                                        }})
                                        requests.append({'insertText':{'objectId': shapeId,'text':'Yearly Developments'}})
                                        requests.append({'updateTextStyle': {
                                                        'objectId': shapeId,
                                                        'style': {'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                                                            'bold': True,
                                                            'fontSize': {'magnitude': 20,'unit': 'PT'}
                                                        },
                                                        'textRange': {'type': 'ALL'},
                                                        'fields': 'fontSize'
                                                    }})
                                        shapeId2 = gen_uuid()
                                        requests = Common.addAOV(requests,gen_uuid(),slideId3)
                                        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId3,sourcelink)
                                        rows = len(val)+1
                                        tableId_0 = gen_uuid()
                                        requests.append({
                                            'createTable': {
                                                'objectId': tableId_0,
                                                'elementProperties': {
                                                    'pageObjectId': slideId3,
                                                    'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':250,'unit': 'PT'} },
                                                    'transform': {
                                                        'scaleX': 1,
                                                        'scaleY': 1,
                                                        'translateX': 22,
                                                        'translateY': 130,
                                                        'unit': 'PT'
                                                      }
                                                },
                                                'rows':rows,
                                                'columns':1
                                            } })
                                        requests.append({'mergeTableCells': {"objectId": tableId_0,"tableRange": {"rowSpan": 1,"columnSpan": 1}}})
                                        requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 0,'columnIndex': 0},'text': k,'insertionIndex': 0}})
                                        requests.append({
                                            'updateTableRowProperties': {
                                                'objectId': tableId_0,
                                                'rowIndices': 0,
                                                'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                                                'fields': 'minRowHeight',
                                            }})
                                        requests.append({
                                            'updateTextStyle': {
                                                'objectId': tableId_0,
                                                'cellLocation': {'rowIndex': 0,'columnIndex': 0},
                                                'style': {
                                                    'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                                                    'bold': False,
                                                    'fontSize': {'magnitude': 14,'unit': 'PT'}
                                                },
                                                'textRange': {'type': 'ALL'},
                                                'fields': 'foregroundColor,bold,fontSize'
                                            }})
                                        requests.append({
                                            'updateTableCellProperties': {
                                                'objectId': tableId_0,
                                                'tableRange': {'location': {'rowIndex': 0,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                                                'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor':  {"red": 0.27,"green": 0.51,"blue": 0.71}}}}},
                                                'fields': 'tableCellBackgroundFill.solidFill.color'
                                            }})
                                        i = 1
                                        for value in val:
                                            requests.append({
                                                    'updateTableCellProperties': {
                                                        'objectId': tableId_0,
                                                        'tableRange': {'location': {'rowIndex':i,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                                                        'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                                                        'fields': 'tableCellBackgroundFill.solidFill.color'
                                                    }})
                                            requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': i,'columnIndex': 0},'text':str(value.encode("utf-8")).replace('\n',''),'insertionIndex': 0}})
                                            requests.append({
                                                        'updateTextStyle': {
                                                            'objectId' : tableId_0,
                                                            'cellLocation': {'rowIndex': i,'columnIndex': 0},
                                                            'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
                                                            'fields': 'fontSize,bold'
                                                        }})
                                            i +=1
        return requests

def main(service_sheet,service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,content_background_image,file_path):
    print('------------Adding Recent_Development Slide')
    if data and service_drive and service_slides and presentationId:
        company_name,company_id = data.get('company_name',''),data.get('company_id','')
        recent_data = data
        if "company_name" in recent_data : del recent_data['company_name']
        if "company_id" in recent_data : del recent_data['company_id']
        if recent_data and presentationId:
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')
            requests = addRecentDataToSlide(service_sheet,service_drive,service_slides,presentationId,recent_data,requests,background_image,insertionIndex,sourcelink,content_background_image,file_path)

    return requests
