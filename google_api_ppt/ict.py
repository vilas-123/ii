from __future__ import print_function
import httplib2
import os
import time
import json
import traceback
import pandas as pd
import common_object as Common
import uuid
import re
from apiclient.http import MediaFileUpload
gen_uuid = lambda:str(uuid.uuid4())
non_decimal = re.compile(r'[^\d.]+')

def dataFrameToExcelFile(by_channel,xlsx_file_name):
    print("------------Genrating ICT ExcelFile")  
    result =''
    graph_dict=dict()
    for each in by_channel:
        budget_spend = each.get("y",'')
        name = each.get("name",'')
        if budget_spend and name: graph_dict.update({name: { "spend" : float(non_decimal.sub('',budget_spend))}})
        
    if graph_dict:
        df = pd.DataFrame(graph_dict)
        df = df.transpose()    
        writer = pd.ExcelWriter(xlsx_file_name, engine='xlsxwriter')
        df.to_excel(writer, sheet_name="spend")
        writer.save()    
        result = xlsx_file_name
    
    return result

def ictCharts(service_sheet,spreadsheetId):
    # import pdb;pdb.set_trace() 
    print("------------Adding charts to ict spreadsheet")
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
        if key =='spend':            
            requests.append({
                "addChart": {
                  "chart": {
                    "spec": {
                      "title": "Total ICT Budget Spend ByChannel",
                      "pieChart": {
                        "legendPosition": "LABELED_LEGEND",
                        # "threeDimensional": True,
                        "pieHole": 0.25,
                        "domain": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 35,"startColumnIndex": 0,"endColumnIndex": 1}]}},
                        "series": {"sourceRange": {"sources": [{"sheetId": sourceSheetId,"startRowIndex": 0,"endRowIndex": 35,"startColumnIndex": 1,"endColumnIndex": 2}]}}}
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
            if k == 'total ict budget spend bychannel': k = "spend"
            result.update({k:each["charts"][0]["chartId"]})
    
    print ("Request-",len(requests)+2)          
    return result

def addTower(requests,data,rgbColor,slideId,x,y,sub_title):
    shapeId_0 = gen_uuid()
    size = {'width': {'magnitude': 260,'unit': 'PT'}, 'height': {'magnitude':132,'unit': 'PT'}}
    transform = {'scaleX': 1, 'scaleY': 1,'translateX': x,'translateY': y,'unit': 'PT' }
    requests.append({
        'createShape': {
            'objectId': shapeId_0,
            'shapeType': 'RECTANGLE',
            'elementProperties': {'pageObjectId': slideId,'size': size,'transform': transform
            }
        }
    })
    shapeProperties = {
          "shapeBackgroundFill": {"propertyState": "NOT_RENDERED"},
          "outline": {"weight": { "magnitude": 0.5,"unit": "PT"},"dashStyle": "SOLID"},
          "contentAlignment": "TOP"
    }       
    requests.append({
        "updateShapeProperties": {
            "objectId": shapeId_0,
            "shapeProperties":shapeProperties,
            "fields": "shapeBackgroundFill,outline,contentAlignment",
      }})    
    requests.append({'insertText':{ 'objectId': shapeId_0,'text':"Total ICT Budget Spend " + sub_title}})
    requests.append({'updateTextStyle': {
        'objectId': shapeId_0,
        'style': {
            'fontSize': {'magnitude': 10,'unit': 'PT'},
            # "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}}
        },
        'fields': 'fontSize'
    }})
    r = rgbColor.get('red')
    g = rgbColor.get('green')
    b = rgbColor.get('blue')
    
    s_size = {'width': {'magnitude': 75,'unit': 'PT'}, 'height': {'magnitude':15,'unit': 'PT'}} 
    t_size = {'width': {'magnitude': 180,'unit': 'PT'}, 'height': {'magnitude':15,'unit': 'PT'}}
    s_x = x + 20
    t_x = s_x + 60
    for each in data:
        name = each.get('name','')
        value = str(each.get('y',''))
        value = value.encode('utf-8')
        if name and value and name != 'Total ICT Expenditure':
            y += 15
            shapeId,textboxId = gen_uuid(),gen_uuid()
            s_transform = {'scaleX': 1, 'scaleY': 1,'translateX': s_x,'translateY': (y+7),'unit': 'PT' }
            t_transform = {'scaleX': 1, 'scaleY': 1,'translateX': t_x,'translateY': (y+2),'unit': 'PT' }
            requests.append({
                'createShape': {
                    'objectId': shapeId,
                    'shapeType': 'RECTANGLE',
                    'elementProperties': {'pageObjectId': slideId,'size': s_size,'transform': s_transform
                    }
                }
            })
            requests.append({
                "updateShapeProperties": {
                    "objectId": shapeId,
                    "shapeProperties":{"shapeBackgroundFill": {'solidFill': {'color': {'rgbColor': rgbColor}}}},
                    "fields": "shapeBackgroundFill",
            }})                        
            requests.append({'insertText':{ 'objectId': shapeId,'text':value}})
            requests.append({'updateTextStyle': {
                'objectId': shapeId,
                'style': {
                    "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}},
                    'bold': True,
                    'fontSize': {'magnitude': 8,'unit': 'PT'}
                },
                'textRange': {'type': 'ALL'},
                'fields': 'bold,fontSize,foregroundColor'
            }})                         
            requests.append({
                'createShape': {
                    'objectId': textboxId,
                    'shapeType': 'TEXT_BOX',
                    'elementProperties': {'pageObjectId': slideId,'size': t_size,'transform': t_transform}
                }})
            requests.append({'insertText':{ 'objectId': textboxId,'text':name}})
            requests.append({
                'updateTextStyle': {
                    'objectId': textboxId,
                    'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
                    'textRange': {'type': 'ALL'},
                    'fields': 'fontSize,'
                }})
            requests.append({
                'createParagraphBullets': {
                    'objectId': textboxId,
                    'textRange': {'type': 'ALL' },
                    'bulletPreset': 'BULLET_ARROW_DIAMOND_DISC'
                }})        
            rgbColor.update({'red': (r + 0.2), 'green': (g + 0.2),'blue': (b + 0.1)})
            
    return requests
    
def addIctDataToSlide(presentationId,filtered_ict_data,requests,background_image,insertionIndex,sourcelink,content_background_image):

    if filtered_ict_data:
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'ICT'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        
        slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
        insertionIndex += 1
        requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
        
        by_function = filtered_ict_data.get('by_function')
        by_segment = filtered_ict_data.get('by_segment')
        by_channel = filtered_ict_data.get('by_channel')
        pie_id=''
        
        if by_channel : pie_id = by_channel.get('spend','')
        
        if by_function or by_segment:
            full_width_flag = False
            if by_function and by_segment:
                 size = {'width': {'magnitude': 335,'unit': 'PT'}, 'height': {'magnitude':139,'unit': 'PT'} } 
            else:
                size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}}
                transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
                full_width_flag = True
            if by_function:
                rgbColor = {'red': 0.78, 'green': 0.47,'blue': 0.15}
                if not full_width_flag : transform = {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT' }
                requests = addTower(requests,by_function,rgbColor,slideId2,23,90,'By Function')
                                                
            if by_segment:
                rgbColor = rgbColor = {'red': 0.0, 'green': 0.77,'blue': 0.80}
                if not full_width_flag : transform= {'scaleX': 1, 'scaleY': 1,'translateX': 364,'translateY': 89, 'unit': 'PT'}
                # requests = addTower(requests,by_function,rgbColor,slideId2,437,90,'By Segment')
                requests = addTower(requests,by_function,rgbColor,slideId2,23,228,'By Segment')
              
        if pie_id:
            size = {'width': {'magnitude': 400,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}}
            # transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 230,'unit': 'PT'}
            transform = {'scaleX': 1,'scaleY': 1,'translateX': 290,'translateY': 90,'unit': 'PT'}
            requests.append({
                'createSheetsChart': {
                    'spreadsheetId': by_channel.get("spreadsheetId"),
                    'chartId': str(pie_id),
                    'linkingMode': 'LINKED',
                    'elementProperties': {
                        'pageObjectId': slideId2,
                        'size': size,
                        'transform':transform 
                    }
                }
            })
            
        requests = Common.addAOV(requests,gen_uuid(),slideId2)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
        
    return requests
            
def main(service_sheet,service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,file_path,content_background_image):
    print('------------Adding ICT Slide')
   
    if data and service_sheet and service_drive and service_slides and presentationId :
        company_name,company_id = data.get('company_name','').replace(" ", "_"),data.get('company_id','')
        filtered_ict_data = dict()
        by_function = data.get('byFunction',[])        
        by_channel = data.get('byChannel',[])
        by_segment = data.get('bySegment',{})
 
        if by_function:filtered_ict_data.update({"by_function" : by_function})
        if by_segment :
            myList=[]
            for k,v in by_segment.items():               
                t1 = k.title()
                t0 = v.get('value',"")                   
                if t0 and t1 : myList.append({'name':t1,'y':t0})
            if myList : filtered_ict_data.update({"by_segment" : myList})         
        if by_channel:
            by_channel = [d for d in by_channel if d['name'] != 'Total ICT Expenditure' and d['name'] !="" and d['y'] !=""]
            ict_charts = ''  
            xlsx_file_name = dataFrameToExcelFile(by_channel,file_path)
            
            if xlsx_file_name:
                try:
                    file_metadata = {'name': 'ict_'+company_name,'mimeType': 'application/vnd.google-apps.spreadsheet'}
                    media = MediaFileUpload(xlsx_file_name,resumable=True)
                    response = service_drive.files().create(body=file_metadata,media_body=media,fields='id').execute()
                    if response :     
                        spreadsheetId = response.get('id')
                        print ('------------Uploaded ICT Spreadsheet with File ID: %s' % spreadsheetId)
                        print('Request- 1')
                        if spreadsheetId : ict_charts = ictCharts(service_sheet,spreadsheetId)
                        if ict_charts : filtered_ict_data.update({"by_channel" : ict_charts})
                except errors.HttpError, error:
                        print ('An error occurred: %s' % error)
                        print (traceback.format_exc())
              
        if filtered_ict_data:
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')                       
            requests = addIctDataToSlide(presentationId,filtered_ict_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
            
    return requests

# if __name__ == '__main__':   
#     start_time = time.time()
#     with open('swot.json') as data_file:    
#         data = json.load(data_file)
#     main(data)
#     print('--- %s seconds ---' % (time.time() - start_time))