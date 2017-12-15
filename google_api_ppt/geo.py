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
import pycountry
import geomap as Map
import io
import xlsxwriter
from apiclient.http import MediaIoBaseDownload
from urlparse import urlparse
gen_uuid = lambda:str(uuid.uuid4())
                    
def getCountryNameList(dict_of_countries):
        full_name_country_dict = {}
        for continent_name in dict_of_countries:
            countries_name_list = []
            for country in pycountry.countries:
                if str(country.alpha_2) in dict_of_countries[continent_name]:
                    countries_name_list.append(country.name)
            full_name_country_dict[continent_name] = countries_name_list
        # print full_name_country_dict
        return full_name_country_dict
    
def addGeographyTable(requests,geo_data,slideId2,size,transform):
        # print dict_of_countries
        tableId_0 = gen_uuid()
        rows = len(geo_data) + 1
        requests.append({
            'createTable': {
                'objectId': tableId_0,
                'elementProperties': {
                    'pageObjectId': slideId2,
                    'size': size,
                    'transform': transform
                },
                'rows':rows,
                'columns': 2
            } })
        requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 0,'columnIndex': 0},'text': "Continent Name",'insertionIndex': 0}})
        requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': 0,'columnIndex': 1},'text': "Presence",'insertionIndex': 0}})
        requests.append({
            'updateTableRowProperties': {
                'objectId': tableId_0,
                # 'rowIndices': [number],
                'tableRowProperties': {'minRowHeight': {'magnitude': 5,'unit': 'PT'}},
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
                'tableColumnProperties':{'columnWidth': {'magnitude': 200,'unit': 'PT'}} ,
                'fields': 'columnWidth'
            }})        
        requests.append({
            'updateTableColumnProperties': {
                'objectId': tableId_0,
                'columnIndices':1,
                'tableColumnProperties':{'columnWidth': {'magnitude': 480,'unit': 'PT'}} ,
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
        requests.append({
            'updateTextStyle': {
                'objectId': tableId_0,
                'cellLocation': {'rowIndex': 0,'columnIndex': 1},
                'style': {
                    'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                    'bold': False,
                    'fontSize': {'magnitude': 14,'unit': 'PT'}
                },
                'textRange': {'type': 'ALL'},
                'fields': 'foregroundColor,bold,fontSize'
            }})
        full_name_country_dict = getCountryNameList(geo_data)
        
        for index, continent_name in enumerate(full_name_country_dict):
        
                requests.append({
                'updateTableCellProperties': {
                    'objectId': tableId_0,
                    'tableRange': {'location': {'rowIndex': index+1,'columnIndex': 0},'rowSpan': 1,'columnSpan': 1},
                    'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                    'fields': 'tableCellBackgroundFill.solidFill.color'
                }})
                requests.append({
                'updateTableCellProperties': {
                    'objectId': tableId_0,
                    'tableRange': {'location': {'rowIndex': index+1,'columnIndex': 1},'rowSpan': 1,'columnSpan': 1},
                    'tableCellProperties': {'tableCellBackgroundFill': {'solidFill': {'color': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0} } } }},
                    'fields': 'tableCellBackgroundFill.solidFill.color'
                }}) 
                requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': index + 1,'columnIndex': 0},'text': continent_name.title(),'insertionIndex': 0}})
                requests.append({'insertText': {'objectId': tableId_0,'cellLocation': {'rowIndex': index + 1,'columnIndex': 1},'text': ", ".join(full_name_country_dict[continent_name]).title(),'insertionIndex': 0}})
                if continent_name:
                        requests.append({
                             'updateTextStyle': {
                                 'objectId' : tableId_0,
                                 'cellLocation': {'rowIndex': index + 1,'columnIndex': 0},
                                 'style': {'fontSize': {'magnitude': 7,'unit': 'PT'}},
                                 'fields': 'fontSize,bold'
                        }})
                        requests.append({
                             'updateTextStyle': {
                                 'objectId' : tableId_0,
                                 'cellLocation': {'rowIndex': index + 1,'columnIndex': 1},
                                 'style': {'fontSize': {'magnitude': 7,'unit': 'PT'}},
                                 'fields': 'fontSize,bold'
                        }})
        return requests

def grouped_dict(data):        
       big_dict={}
       for each in data:
           for k,v in each.items():
               if not big_dict.has_key(k):big_dict.update({k:[v]})
               else:
                   lists = []
                   lists = big_dict.get(k)
                   lists.append(v)
                   big_dict.update({k:lists})
       return big_dict

def chunks(l, n):
    for i in range(0, len(l), n):
        yield l[i:i + n]

def addGeoDataToSlide(service_sheet,service_drive,service_slides,access_token,presentationId,company_name,geo_data,requests,background_image,insertionIndex,sourcelink,img_path,content_background_image):

        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'Geographical Presence'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title) 

        Map.generateMap(geo_data, img_path)
        
        # upload = service_drive.files().create(body={'name': company_name+'_map', 'mimeType':'image/jpeg'},media_body=img_path).execute()
        # file_id = upload.get('id')
        if img_path:
                # image_url = '%s&access_token=%s' % (service_drive.files().get_media(fileId=file_id).uri, access_token)
                domain = '{uri.scheme}://{uri.netloc}/'.format(uri=urlparse(background_image))
                image_url=''
                # if os.path.exists('/d/'+img_path): image_url = domain+ img_path.lstrip('../web')
                if os.path.exists(img_path): image_url = domain+ img_path.lstrip('../web')
                image_id = gen_uuid() 
                insertionIndex +=1
                slideId3,slide_titleId3,slide_bodyId3 = gen_uuid(),gen_uuid(),gen_uuid()
                requests = Common.addContentSlide(requests,slideId3,slide_titleId3,slide_bodyId3,insertionIndex,title,content_background_image)
                requests = Common.addAOV(requests,gen_uuid(),slideId3)
                if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId3,sourcelink)
                if image_url:
                        requests.append({
                            'createImage': {
                                'objectId': image_id,
                                'url': image_url,
                                'elementProperties': {
                                    'pageObjectId': slideId3,
                                    'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}},
                                    'transform': {
                                        'scaleX': 1,
                                        'scaleY': 1,
                                        'translateX': 22,
                                        'translateY': 89,
                                        'unit': 'PT'
                                    }
                                }
                            }
                        })
        insertionIndex += 1
        slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
        requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
        requests = Common.addAOV(requests,gen_uuid(),slideId2)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
        size = {'width': {'magnitude': 800,'unit': 'PT'},'height': {'magnitude':10000,'unit': 'PT'}}
        transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
        requests = addGeographyTable(requests,geo_data,slideId2,size,transform)
        # service_drive.delete(file_id).execute()
        return requests


def main(service_sheet,service_drive,service_slides,access_token,data,presentationId,requests,background_image,sourcelink,img_path,content_background_image):
        # import pdb;pdb.set_trace()
        print('------------Adding Geographical Slide')
        if data and service_sheet and service_drive and service_slides and presentationId and access_token:
            company_name,company_id = data.get('company_name',''),data.get('company_id','')
            geo_data = data
            if "source_link" in geo_data:del geo_data["source_link"]
            if "company_name" in geo_data:del geo_data['company_name']
            if "company_id" in geo_data:del geo_data['company_id']
            if geo_data and presentationId: 
                presentation = service_slides.presentations().get(presentationId=presentationId).execute()
                insertionIndex = len(presentation.get('slides'))
                print ('The presentation contains {} slides:'.format(insertionIndex))
                print('Request- 1')                       
                requests = addGeoDataToSlide(service_sheet,service_drive,service_slides,access_token,presentationId,company_name,geo_data,requests,background_image,insertionIndex,sourcelink,img_path,content_background_image)
        
        return requests