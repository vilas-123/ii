from __future__ import print_function
import httplib2
import os
import time
import json
import traceback
import pandas as pd
import common_object as Common
import uuid
gen_uuid = lambda:str(uuid.uuid4())

def addPeopleDataToSlide(presentationId,filtered_pepople_data,requests,background_image,insertionIndex,sourcelink,content_background_image):
    if filtered_pepople_data:        
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'Key People'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
    
        for department in ['c-suite','information_technology','tedd','finance']:
            employee_list = filtered_pepople_data.get(department,[])
            if employee_list:
                key = department.replace('_',' ').upper()
                insertionIndex += 1
                slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
                requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
                
                size = {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':25,'unit': 'PT'}}
                transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT'}
                rgbColor = {"red": 0.27,"green": 0.51,"blue": 0.71}
                textboxId = gen_uuid()
                requests.append({
                    'createShape': {
                        'objectId': textboxId,
                        'shapeType': 'TEXT_BOX',
                        'elementProperties': {'pageObjectId': slideId2,'size': size,'transform': transform}
                    }
                })
                shapeProperties = {
                      "shapeBackgroundFill": {"solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}},
                      "outline": {
                        "outlineFill": {"solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}},
                        "weight": { "magnitude": 1,"unit": "PT"},
                        "dashStyle": "SOLID"
                      },
                      "contentAlignment": "MIDDLE"
                    }       
                requests.append({
                    "updateShapeProperties": {
                        "objectId": textboxId,
                        "shapeProperties":shapeProperties,
                        "fields": "shapeBackgroundFill,outline,contentAlignment",
                }})                
                requests.append({'insertText':{ 'objectId': textboxId,'text':key}})
                
                requests.append({'updateTextStyle': {
                    'objectId': textboxId,
                    'style': {
                        "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}},
                        'fontSize': {'magnitude': 14,'unit': 'PT'}},
                    'textRange': {'type': 'ALL'},
                    'fields': 'fontSize,foregroundColor'
                }})
                
                size = {'width': {'magnitude': 120,'unit': 'PT'}, 'height': {'magnitude':65,'unit': 'PT'}}
                i=0
                if len(employee_list) > 12 : employee_list=employee_list[:12]
                for employee in employee_list :
                    designation = employee.get('title','')
                    fullName = employee.get('fullName','')
                    image_url = employee.get('image_url','')
                    if "vacant-" in fullName.lower():continue
                    transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 119,'unit': 'PT'}
                    t_transform  = {'scaleX': 1,'scaleY': 1,'translateX': 85,'translateY': 119,'unit': 'PT'}
                    if i in [1,4,7] :
                        transform.update({'translateX': 247})
                        t_transform.update({'translateX': 307})
                    if i in [2,5,8] :
                        transform.update({'translateX': 472})
                        t_transform.update({'translateX': 532})
                    if i in [3,4,5] :
                        transform.update({'translateY': 198})
                        t_transform.update({'translateY': 198})
                    if i in [6,7,8] :
                        transform.update({'translateY': 288})
                        t_transform.update({'translateY': 288})
                        
                    textboxId, textboxId_1,imgId= gen_uuid(),gen_uuid(),gen_uuid()
                    if image_url and imgId and slideId2 and transform:                        
                        requests.append({
                            "createImage": {
                                "objectId": imgId,
                                "elementProperties": {
                                    "pageObjectId": slideId2,
                                    "size": {'width': {'magnitude': 60,'unit': 'PT'}, 'height': {'magnitude':60,'unit': 'PT'}},
                                    "transform": transform,
                                  },
                                "url": image_url,                          
                        }})
                    
                    emp_text = fullName +'''
'''+designation
                    if emp_text:
                        requests.append({
                            'createShape': {
                                'objectId': textboxId,
                                'shapeType': 'TEXT_BOX',
                                'elementProperties': {'pageObjectId': slideId2,'size': size,'transform': t_transform}
                            }
                        })                    
                        requests.append({'insertText':{ 'objectId': textboxId,'text':emp_text}})
                        if fullName:
                            requests.append({'updateTextStyle': {
                                'objectId': textboxId,
                                'style': {
                                    'foregroundColor': {"opaqueColor": {"rgbColor": {"red": 0.0,"green": 0.0,"blue": 0.93}}},
                                    'fontSize': {'magnitude': 10,'unit': 'PT'},
                                    'bold': True
                                },
                                'textRange': {
                                    "startIndex": 0,
                                    "endIndex": len(fullName),
                                    "type": 'FIXED_RANGE' ,
                                },
                                'fields': 'foregroundColor,bold,fontSize'
                            }})
                        if designation:
                            requests.append({'updateTextStyle': {
                                'objectId': textboxId,
                                'style': {'fontSize': {'magnitude': 10,'unit': 'PT'}},
                                'textRange': {
                                    "startIndex": len(fullName),
                                    "endIndex": len(fullName) +1+ len(designation),
                                    "type": 'FIXED_RANGE' ,
                                },
                                'fields': 'fontSize'
                            }})                        
                    i += 1
                                
                requests = Common.addAOV(requests,gen_uuid(),slideId2)
                if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
                               
    return requests
   
def filteredPeopleData(access_token,service_drive,people_data,default_url):
    filtered_pepople_data = dict()
    image_directory ='../web/people_images'
    for department,department_data in people_data.items():
        element = list()
        department_employee = department_data.get('children',[])
        for employee in department_employee:
            title = employee.get('title','')
            fullName = employee.get('fullName','')
            image_url = employee.get('image_url','').encode("utf-8")
            image_url = Common.imageUpload(access_token,service_drive,image_url,fullName,image_directory,default_url)
            if title or fullName : element.append({'title':title,'fullName':fullName,'image_url':image_url})        
        if element : filtered_pepople_data.update({ department:element}) 
    return filtered_pepople_data

def main(access_token,service_drive,service_slides,data,presentationId,requests,background_image,sourcelink,default_url,content_background_image):

    print('------------Adding Key People Slide')
    if data and service_slides and presentationId :
        company_name,company_id = data.get('company_name',''),data.get('company_id','')
        pepople_data = data
        if "company_name" in pepople_data : del pepople_data['company_name']
        if "company_id" in pepople_data : del pepople_data['company_id']
        
        filtered_pepople_data = dict()
        if pepople_data : filtered_pepople_data = filteredPeopleData(access_token.encode("utf-8"),service_drive,pepople_data,default_url)

        if filtered_pepople_data:
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')
            requests = addPeopleDataToSlide(presentationId,filtered_pepople_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
        
    return requests
    