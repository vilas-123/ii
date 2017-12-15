from __future__ import print_function
import httplib2
import os
from apiclient.http import MediaFileUpload
from apiclient import discovery
from oauth2client import client
from oauth2client import tools
from oauth2client.file import Storage
import time
import json
import traceback
import pandas as pd
import common_object as Common
import uuid
gen_uuid = lambda:str(uuid.uuid4())

def overviewData(overview):
    # print (json.dumps(overview,indent=2))

    overview_data = {'overview':"",'key_facts':{},'subsidiary':''}
    if "summarized_description" in overview_data["overview"]:
        description = overview.get('summarized_description','')
    else: description = overview.get('description','')
    description = Common.dynamic_data(str(description.encode("utf-8")),700)
    overview_data.update({'overview':description})    
    if overview.get('website','') : overview_data['key_facts'].update({'website':overview.get('website')})
    if overview.get('founded','') : overview_data['key_facts'].update({'founded':overview.get('founded')})
    if overview.get('employees','') : overview_data['key_facts'].update({'employees':overview.get('employees')})
    if overview.get('headquarter','') : overview_data['key_facts'].update({'headquarter':overview.get('headquarter')})
    if overview.get('address','') : overview_data['key_facts'].update({'address':overview.get('address')})
    if overview.get('class','') : overview_data['key_facts'].update({'class':overview.get('geographic_presence')})
    
    subsidiary = overview.get("subsidiary",{})
    subsidiary_row_list=[]
    if subsidiary:
        name,children = subsidiary.get("name",''),subsidiary.get('children',[])
        if children:
            for child in children:
                name_0,children_0 = child.get("name",''),child.get('children',[])
                if children_0:
                    for child in children_0:
                        name_1,children_1 = child.get("name",''),child.get('children',[])
                        if children_1:
                            for child in children_1:
                                if subsidiary_row_list : last = subsidiary_row_list[-1]
                                else :last =["","",""]
                                new = [name_0,name_1,child.get("name",'')]
                                if len([i for i, j in zip(last, new) if i == j]) < 3:subsidiary_row_list.append(new)
                        else : subsidiary_row_list.append([name_0,name_1,""])
                else : subsidiary_row_list.append([name_0,"",""])
    overview_data.update({'subsidiary':subsidiary_row_list}) 
    return overview_data

def addOverviewDataToSlide(service_slides,presentationId,overview_data,requests,background_image,insertionIndex,sourcelink,content_background_image):
    overview = overview_data.get('overview',{})
    key_facts = overview_data.get('key_facts',{})
    subsidiary = overview_data.get('subsidiary',{})
    # print (overview)
    if overview or key_facts or subsidiary:
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'Company Overview'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        
    if overview or key_facts:
        # import pdb;pdb.set_trace()
        insertionIndex += 1
        full_width_flag = False
        if overview and key_facts:
            size = {'width': {'magnitude': 335,'unit': 'PT'}, 'height': {'magnitude':275,'unit': 'PT'} } 
        else:
            size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':275,'unit': 'PT'}}
            transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
            tableColumnProperties = {'columnWidth': {'magnitude': 340,'unit': 'PT'}}
            full_width_flag = True
            
        slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
        requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
        
        tableId_0,tableId_1 = gen_uuid(),gen_uuid()
        shapeId = gen_uuid()                
        requests.append({
            'createShape': {
                'objectId': shapeId,
                'shapeType': 'RECTANGLE',
                'elementProperties': {
                    'pageObjectId': slideId2,
                    'size': {'width': {'magnitude': 675,'unit': 'PT'}, 'height': {'magnitude':275,'unit': 'PT'}},
                    'transform': {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
                }
            }
        })
        requests.append({
            "updateShapeProperties": {
                "objectId": shapeId,
                "shapeProperties": {"shapeBackgroundFill": {'solidFill': {'color': {'rgbColor': {'red': 0.91,'green': 0.91,'blue': 0.91} } } }},
                "fields": 'shapeBackgroundFill',
        }})
        
        if overview:
            if not full_width_flag : transform = {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT' }
            requests.append({
                'createTable': {
                    'objectId': tableId_0,
                    'elementProperties':{ 
                        'pageObjectId': slideId2,
                        'size': size,
                        'transform': transform
                    },
                    'rows': 2,
                    'columns':1
                }})
            requests.append({
                "updateTableBorderProperties": {
                    "objectId": tableId_0,
                    "tableRange": {"location": {'rowIndex': 1,'columnIndex': 0},"rowSpan": 1,"columnSpan": 1},
                    "borderPosition": 'BOTTOM',
                    "tableBorderProperties": {
                        "tableBorderFill": {'solidFill': {'color': {'rgbColor': {'red': 0.91,'green': 0.91,'blue': 0.91} } } },
                        "weight": {"magnitude": 0.1,"unit": 'PT',}
                    },
                    "fields": 'tableBorderFill,weight',
            }})
            requests.append({
                'updateTableRowProperties': {
                    'objectId': tableId_0,
                    'rowIndices': 0,
                    'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                    'fields': 'minRowHeight',
                }})
            requests.append({
                'updateTableRowProperties': {
                    'objectId': tableId_0,
                    'rowIndices': 1,
                    'tableRowProperties': {'minRowHeight': {'magnitude': 235,'unit': 'PT'}},
                    'fields': 'minRowHeight',
                }}) 
            requests.append({
                'updateTableCellProperties': {
                    'objectId': tableId_0,
                    'tableRange': {'location': {'rowIndex': 0,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                    'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {"red": 0.27,"green": 0.51,"blue": 0.71} } } } },
                    'fields': 'tableCellBackgroundFill.solidFill.color'
                }})       
            requests.append({
                'insertText': {
                    'objectId': tableId_0,
                    'cellLocation': {'rowIndex': 0,'columnIndex': 0},
                    'text': 'Overview',
                    'insertionIndex': 0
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
                'insertText': {
                    'objectId': tableId_0,
                    'cellLocation': {'rowIndex': 1,'columnIndex': 0},
                    'text': overview,
                    'insertionIndex': 0
                }})
            
            requests.append({
            'updateTableCellProperties': {
                'objectId': tableId_0,
                'tableRange': {'location': {'rowIndex': 1,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 0.91,'green': 0.91,'blue': 0.91} } } }},
                'fields': 'tableCellBackgroundFill.solidFill.color'
            }}) 
            requests.append({
                'updateTextStyle': {
                    'objectId' : tableId_0,
                    'cellLocation': {'rowIndex': 1,'columnIndex': 0},
                    'style': {'fontSize': {'magnitude': 10,'unit': 'PT'}},
                    'fields': 'fontSize'
                } })
          
        if key_facts:                 
            if not full_width_flag :
                transform = {'scaleX': 1, 'scaleY': 1,'translateX': 357,'translateY': 89, 'unit': 'PT'}
                tableColumnProperties = {'columnWidth': {'magnitude': 170,'unit': 'PT'}}
            rows = len(key_facts.keys())+1
            requests.append({
                'createTable': {
                    'objectId': tableId_1,
                    'elementProperties': {
                        'pageObjectId': slideId2,
                        'size': size,
                        'transform': transform
                    },
                    'rows': rows,
                    'columns': 2
                } })
            requests.append({'mergeTableCells': {"objectId": tableId_1,"tableRange": {"rowSpan": 1,"columnSpan": 2}}})
            requests.append({'insertText': {'objectId': tableId_1,'cellLocation': {'rowIndex': 0,'columnIndex': 0},'text': 'Key Facts','insertionIndex': 0}})
            requests.append({
                'updateTextStyle': {
                    'objectId': tableId_1,
                    'cellLocation': {'rowIndex': 0,'columnIndex': 0},
                    'style': {
                        'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                        'bold': False,
                        'fontSize': {'magnitude': 14,'unit': 'PT'}
                    },
                    # 'textRange': {'type': 'ALL'},
                    'fields': 'foregroundColor,bold,fontSize'
                }})            
            requests.append({
                'updateTableRowProperties': {
                    'objectId': tableId_1,
                    # 'rowIndices': [number],
                    'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                    'fields': 'minRowHeight',
                }})         
            requests.append({
                'updateTableCellProperties': {
                    'objectId': tableId_1,
                    'tableRange': {'location': {'rowIndex': 0,'columnIndex': 0},'rowSpan': 1,'columnSpan': 2},
                    'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {"red": 0.27,"green": 0.51,"blue": 0.71}}}}},
                    'fields': 'tableCellBackgroundFill.solidFill.color'
                }})
            requests.append({
                'updateTableColumnProperties': {
                    'objectId': tableId_1,
                    'columnIndices':0,
                    'tableColumnProperties':tableColumnProperties ,
                    'fields': 'columnWidth'
                }})        
            requests.append({
                'updateTableColumnProperties': {
                    'objectId': tableId_1,
                    'columnIndices':1,
                    'tableColumnProperties':tableColumnProperties ,
                    'fields': 'columnWidth'
                }})
            
            for index,key in enumerate(key_facts.keys()):
                r = index + 1                
                label_txt = str(key_facts.get(key,''))
                label_txt = label_txt.encode('utf-8')
                if key and label_txt:                    
                    requests.append({
                        'updateTableCellProperties': {
                            'objectId': tableId_1,
                            'tableRange': {'location': {'rowIndex': r,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                            'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 0.91,'green': 0.91,'blue': 0.91} } } }},
                            'fields': 'tableCellBackgroundFill.solidFill.color'
                        }})
                    requests.append({
                        'updateTableCellProperties': {
                            'objectId': tableId_1,
                            'tableRange': {'location': {'rowIndex': r,'columnIndex': 1},'rowSpan': 1,'columnSpan': 1},
                            'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 0.91,'green': 0.91,'blue': 0.91} } } }},
                            'fields': 'tableCellBackgroundFill.solidFill.color'
                        }})                     
                    requests.append({'insertText': {'objectId': tableId_1,'cellLocation': {'rowIndex': r,'columnIndex': 0},'text': key.title(),'insertionIndex': 0}})
                    requests.append({'insertText': {'objectId': tableId_1,'cellLocation': {'rowIndex': r,'columnIndex': 1},'text': label_txt,'insertionIndex': 0}})
                    requests.append({
                        'updateTextStyle': {
                            'objectId' : tableId_1,
                            'cellLocation': {'rowIndex': r,'columnIndex': 0},
                            'style': {'fontSize': {'magnitude': 10,'unit': 'PT'},'bold': True},
                            'fields': 'fontSize,bold'
                        }})
                    requests.append({
                        'updateParagraphStyle': {
                            'objectId' : tableId_1,
                            'cellLocation': {'rowIndex': r,'columnIndex': 1},
                            'style': {'alignment': 'START','spaceAbove': {'magnitude': 0,'unit': 'PT'},'spaceBelow': {'magnitude': 0,'unit': 'PT'}},
                            "fields": 'alignment,spaceAbove,spaceBelow'
                        }})
                    requests.append({
                        'updateTextStyle': {
                            'objectId' : tableId_1,
                            'cellLocation': {'rowIndex': r,'columnIndex': 1},
                            'style': {'fontSize': {'magnitude': 10,'unit': 'PT'}},
                            "fields": 'fontSize'
                        }})
        
        requests = Common.addAOV(requests,gen_uuid(),slideId2)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)

    if subsidiary:
        slide_list = chunks_by_rows(subsidiary,7,2)    #print (r)
        if (slide_list) >= 2:
            for  subsidiary_row_list in slide_list[:2]:
                # if index1 == 2 :break            
                insertionIndex += 1
                shapeId = gen_uuid()
                rows = len(subsidiary_row_list)+1
                slideId3,slide_titleId3,slide_bodyId3 = gen_uuid(),gen_uuid(),gen_uuid()
                requests = Common.addContentSlide(requests,slideId3,slide_titleId3,slide_bodyId3,insertionIndex,title,content_background_image)
                tableId_0 = gen_uuid()
                requests.append({
                    'createTable': {
                        'objectId': tableId_0,
                        'elementProperties': {
                            'pageObjectId': slideId3,
                            'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'} },
                            'transform': {
                                'scaleX': 1,
                                'scaleY': 1,
                                'translateX': 22,
                                'translateY': 89,
                                'unit': 'PT'
                              }
                        },
                        'rows':rows,
                        'columns': 3
                    } })
                requests.append({'mergeTableCells': {"objectId": tableId_0,"tableRange": {"rowSpan": 1,"columnSpan": 3}}})
                requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 0,'columnIndex': 0},'text': 'Subsidiary','insertionIndex': 0}})
                requests.append({
                    'updateTableRowProperties': {
                        'objectId': tableId_0,
                        # 'rowIndices': [number],
                        'tableRowProperties': {'minRowHeight': {'magnitude': 3,'unit': 'PT'}},
                        'fields': 'minRowHeight',
                    }})         
                requests.append({
                    'updateTableCellProperties': {
                        'objectId': tableId_0,
                        'tableRange': {'location': {'rowIndex': 0,'columnIndex': 0},'rowSpan': 1,'columnSpan': 2},
                        'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {"red": 0.27,"green": 0.51,"blue": 0.71}}}}},
                        'fields': 'tableCellBackgroundFill.solidFill.color'
                    }})
                requests.append({
                    'updateTableColumnProperties': {
                        'objectId': tableId_0,
                        'columnIndices':0,
                        'tableColumnProperties':{'columnWidth': {'magnitude': 225,'unit': 'PT'}} ,
                        'fields': 'columnWidth'
                    }})        
                requests.append({
                    'updateTableColumnProperties': {
                        'objectId': tableId_0,
                        'columnIndices':1,
                        'tableColumnProperties':{'columnWidth': {'magnitude': 225,'unit': 'PT'}} ,
                        'fields': 'columnWidth'
                    }})
                requests.append({
                    'updateTableColumnProperties': {
                        'objectId': tableId_0,
                        'columnIndices':2,
                        'tableColumnProperties':{'columnWidth': {'magnitude': 230,'unit': 'PT'}} ,
                        'fields': 'columnWidth'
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
                requests = Common.addAOV(requests,gen_uuid(),slideId3)
                if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId3,sourcelink)
                for value in subsidiary_row_list:
                    #value = [x.encode('UTF8') for x in value]
                    c = [0,1,2]
                    for list1, column in zip(value,c): #value = [x.encode('UTF8') for x in value]
                        index = subsidiary_row_list.index(value)
                        line = index +1
                        #requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': column},'text':list1,'insertionIndex': 0}})
                        requests.append({
                            'updateTableCellProperties': {
                                'objectId': tableId_0,
                                'tableRange': {'location': {'rowIndex': line,'columnIndex': column},'rowSpan': 1,'columnSpan': 1},
                                'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                                'fields': 'tableCellBackgroundFill.solidFill.color'
                            }}) 
                        if subsidiary_row_list[index][column] == subsidiary_row_list[index-1][column]:
                            requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': column},'text':" ",'insertionIndex': 0}})
                        else:
                            requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': column},'text':list1,'insertionIndex': 0}})
                        if list1:
                            requests.append({
                                'updateTextStyle': {
                                    'objectId' : tableId_0,
                                    'cellLocation': {'rowIndex': line,'columnIndex': column},
                                    'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
                                    'fields': 'fontSize,bold'
                                }})
               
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

def main(service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,content_background_image):
   
    print('------------Adding Overview Slide')
    if data and service_drive and service_slides and presentationId:
        company_name,company_id = data.get('company_name',''),data.get('company_id','')
        #,data.get('company_id','')
        overview = data.get('overview',{})
        overview_data = overviewData(overview)
       
        if overview_data and presentationId: 
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')                       
            requests = addOverviewDataToSlide(service_slides,presentationId,overview_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
    
    return requests