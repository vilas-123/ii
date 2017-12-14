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
gen_uuid = lambda:str(uuid.uuid4())

def vendorData(vendor):
    vendor_data_list=[]
    vendor_data = vendor
    if vendor_data :
            for cat in vendor_data:
                category = cat.get('category',"")
                vendorList = cat.get('vendorList',[])
                if vendorList:
                    for ven in vendorList:
                        vendor=ven.get("vendor_name","")
                        product_list = ven.get("product_list",[])
                        if product_list:
                            for product in product_list:                        
                                if vendor_data_list : last = vendor_data_list[-1]
                                else :last =["","",""]
                                new = [category,vendor,product]
                                if len([i for i, j in zip(last, new) if i == j]) < 3:vendor_data_list.append(new)
                        else : vendor_data_list.append([category,vendor,""])
                else : vendor_data_list.append([category,"",""])
    return vendor_data_list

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


def addVendorDataToSlide(service_slides,presentationId,vendor_data,requests,background_image,insertionIndex,sourcelink,content_background_image):
    slideId,slide_titleId = gen_uuid(),gen_uuid()
    title = 'Vendor Landscape'
    requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
    if vendor_data:
        slide_list = chunks_by_rows(vendor_data,7,5)
        # slide_list[0][6][0])
        count = 0
        for vendor_data_list in slide_list:
            insertionIndex +=1
            if slide_list.index(vendor_data_list) == 2 :break
            slideId3,slide_titleId3,slide_bodyId3 = gen_uuid(),gen_uuid(),gen_uuid()
            requests = Common.addContentSlide(requests,slideId3,slide_titleId3,slide_bodyId3,insertionIndex,title,content_background_image)
            shapeId = gen_uuid()
            # requests.append({
            #     'createShape': {
            #     'objectId': shapeId,
            #     'shapeType': 'RECTANGLE',
            #     'elementProperties': {
            #         'pageObjectId': slideId3,
            #         'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}},
            #         'transform': {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
            #     }
            #     }
            #     })
            rows = len(vendor_data_list)+1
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
                   'columns':3
               } })
            # if count == 1:
            #     if (slide_list[count-1]):
            #         requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 1,'columnIndex': 0},'text':slide_list[count-1][6][0],'insertionIndex': 0}})
            count += 1
            for i, value in enumerate(["CATEGORY","VENDOR","PRODUCT"]):
                requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 0,'columnIndex': i},'text': value.title(),'insertionIndex': 0}})
                requests.append({
                    'updateTextStyle': {
                        'objectId': tableId_0,
                        'cellLocation': {'rowIndex': 0,'columnIndex': i},
                        'style': {
                            'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                            'bold': False,
                            'fontSize': {'magnitude': 14,'unit': 'PT'}
                        },
                        'textRange': {'type': 'ALL'},
                        'fields': 'foregroundColor,bold,fontSize'
                    }})
                requests.append({
                'updateTableRowProperties': {
                    'objectId': tableId_0,
                    'rowIndices': 0,
                    'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
                    'fields': 'minRowHeight',
                }})
                requests.append({
                    'updateTableCellProperties': {
                        'objectId': tableId_0,
                        'tableRange': {'location': {'rowIndex': 0,'columnIndex': 0},'rowSpan': 1,'columnSpan': 3},
                        'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {"red": 0.27,"green": 0.51,"blue": 0.71}}}}},
                        'fields': 'tableCellBackgroundFill.solidFill.color'
                    }})        
            for index, value in enumerate(vendor_data_list):
                # print (json.dumps(value))
                for c in range (0,3):                    
                    line = index +1                    
                    requests.append({
                    'updateTableCellProperties': {
                        'objectId': tableId_0,
                        'tableRange': {'location': {'rowIndex':line,'columnIndex': c},'rowSpan': 1,'columnSpan': 1},
                        'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                        'fields': 'tableCellBackgroundFill.solidFill.color'
                    }}) 
                    if index > 0: prev_val = vendor_data_list[index-1][c]
                    else : prev_val=''
                    if value[c] != prev_val:
                        requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': c},'text':str(value[c]),'insertionIndex': 0}})
                        requests.append({
                        'updateTextStyle': {
                            'objectId' : tableId_0,
                            'cellLocation': {'rowIndex': line,'columnIndex': c},
                            'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
                            'fields': 'fontSize,bold'
                        }})
            # for value in vendor_data_list:
            #     c = [0,1,2]
            #     for list1, column in zip(value,c):
            #         index = vendor_data_list.index(value)
            #         line = index +1
            #         
            #         if list1:   
            #             if vendor_data_list[index][column] == vendor_data_list[index-1][column]:requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': column},'text':" ",'insertionIndex': 0}})
            #             else:requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': line,'columnIndex': column},'text':list1,'insertionIndex': 0}})
            #         
            #             requests.append({
            #                 'updateTextStyle': {
            #                     'objectId' : tableId_0,
            #                     'cellLocation': {'rowIndex': line,'columnIndex': column},
            #                     'style': {'fontSize': {'magnitude': 8,'unit': 'PT'}},
            #                     'fields': 'fontSize,bold'
            #                 }})
           

            requests = Common.addAOV(requests,gen_uuid(),slideId3)
            if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId3,sourcelink)        
    return requests

def main(service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,content_background_image):

    print('------------Adding Vendor_landscape Slide')
    if data and service_drive and service_slides and presentationId:
        if "company_name" and "company_id" in data:
            company_name,company_id = data.get('company_name',''),data.get('company_id','')
        if "company_name" and "company_id" not in data: company_id = company_name = " " 
        
        vendor = data["company_data"]
        vendor_data = vendorData(vendor)
        
        if vendor_data and presentationId: 
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')                       
            requests = addVendorDataToSlide(service_slides,presentationId,vendor_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
            
    return requests