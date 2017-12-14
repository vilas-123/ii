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

def filterStrategyData(data_list,word_limit):    
    data_list.sort(key = lambda s: len(s))
    data_list = Common.dataRowByWordLimit(data_list,word_limit)
    return data_list

def strategyData(data):
    
    strategy_data = list() 
    for element in data:
        subtext = element.get('subtext',{})
        subtext = subtext.get('subtext',[])        
        subtext_list = list()
        wordlimit =700
        if len(subtext) > 1 :
            wordlimit = 350
            subtext = subtext[:2]
        for ele in subtext:
            value_list = ele.get('subtext',[])
            heading = ele.get('heading','')
            if value_list : value_list = filterStrategyData(value_list,wordlimit)
            subtext_list.append({'heading':heading,'subtext':value_list})
        if subtext_list : strategy_data.append(subtext_list)
    return strategy_data

def addStrategyDataToSlide(presentationId,filtered_strategy_data,requests,background_image,insertionIndex,sourcelink,content_background_image):

    if filtered_strategy_data:        
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'Strategy'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        
        for element in filtered_strategy_data:
            insertionIndex += 1
            full_height_flag = False
            first_box_size = {'width': {'magnitude': 150,'unit': 'PT'}, 'height': {'magnitude':65,'unit': 'PT'}}                    
            size = {'width': {'magnitude': 525,'unit': 'PT'}, 'height': {'magnitude':270,'unit': 'PT'}}
            if len(element) == 1:
                transform = {'scaleX': 1,'scaleY': 1,'translateX': 172,'translateY': 89,'unit': 'PT'}
                first_box_transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 190,'unit': 'PT'}
                full_height_flag = True
            
            slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
            requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
            for index, each in enumerate(element):
                heading = each.get("heading","")
                subtext = each.get("subtext",[])
                if index == 0:rgbColor = {"red": 0.80,"green": 0.40,"blue": 0.0}
                if index == 1:rgbColor = {"red": 0.74,"green": 0.93,"blue": 0.41}
                if not full_height_flag:
                    size = {'width': {'magnitude': 525,'unit': 'PT'}, 'height': {'magnitude':130,'unit': 'PT'}}
                    if index == 0:
                        transform = {'scaleX': 1,'scaleY': 1,'translateX': 172,'translateY': 89,'unit': 'PT'}
                        first_box_transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 121,'unit': 'PT'}                    
                    if index == 1:
                        transform = {'scaleX': 1,'scaleY': 1,'translateX': 172,'translateY': 229,'unit': 'PT'}
                        first_box_transform = {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 261,'unit': 'PT'}
                    
                    
                shapeId_0, shapeId_1 = gen_uuid(), gen_uuid()
                requests.append({
                    'createShape': {
                        'objectId': shapeId_0,
                        'shapeType': 'ROUND_RECTANGLE',
                        'elementProperties': {'pageObjectId': slideId2,'size': first_box_size,'transform': first_box_transform }
                    }})
                shapeProperties = {
                      "shapeBackgroundFill": {
                        "solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}
                      },
                      "outline": {
                        "outlineFill": {
                          "solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}
                        },
                        "weight": { "magnitude": 1,"unit": "PT"},
                        "dashStyle": "SOLID"
                      },
                      "contentAlignment": "MIDDLE"
                    }       
                requests.append({
                        "updateShapeProperties": {
                            "objectId": shapeId_0,
                            "shapeProperties":shapeProperties,
                            "fields": "shapeBackgroundFill,outline,contentAlignment",
                      }})                
                if heading:
                    requests.append({'insertText':{ 'objectId': shapeId_0,'text':heading}})
                    # requests.append({'updateTextStyle': {
                    #     'objectId': shapeId_0,
                    #     'style': {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}}},
                    #     'fields': 'foregroundColor'
                    # }})
                requests.append({
                    'createShape': {
                        'objectId': shapeId_1,
                        'shapeType': 'ROUND_RECTANGLE',
                        'elementProperties': {'pageObjectId': slideId2,'size': size,'transform': transform }
                    }})
                shapeProperties = {
                      "shapeBackgroundFill": {
                        "propertyState": "NOT_RENDERED",
                        "solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}
                      },
                      "outline": {
                        "outlineFill": {
                          "solidFill": {"color": {"rgbColor": rgbColor},"alpha": 1}
                        },
                        "weight": { "magnitude": 1,"unit": "PT"},
                        "dashStyle": "SOLID"
                      },
                      "contentAlignment": "MIDDLE"
                    }       
                requests.append({
                        "updateShapeProperties": {
                            "objectId": shapeId_1,
                            "shapeProperties":shapeProperties,
                            "fields": "shapeBackgroundFill,outline,contentAlignment",
                      }})
                
                t = '''
'''.join(subtext)
                if t:
                    t = t.rstrip()
                    requests.append({'insertText':{ 'objectId': shapeId_1,'text':t.encode("utf-8")}})
                    requests.append({'updateTextStyle': {
                        'objectId': shapeId_1,
                        'style': {'fontSize': {'magnitude': 10,'unit': 'PT'}},
                        'fields': 'fontSize'
                    }})
                    requests.append({
                        'createParagraphBullets': {
                            'objectId': shapeId_1,
                            'textRange': {'type': 'ALL' },
                            'bulletPreset': 'BULLET_ARROW_DIAMOND_DISC'
                    }})
            requests = Common.addAOV(requests,gen_uuid(),slideId2)
            if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)        
    return requests

def main(service_slides,data,presentationId,requests,background_image,sourcelink,content_background_image):
    print('------------Adding Strategy Slide')
    if service_slides and data and presentationId :
        strategy_data = data.get('data',{})
        filtered_strategy_data = dict()
        if strategy_data:
            filtered_strategy_data = strategyData(strategy_data)
            
        if filtered_strategy_data:
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')
            requests = addStrategyDataToSlide(presentationId,filtered_strategy_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
            
    return requests

# if __name__ == '__main__':   
#     start_time = time.time()
#     with open('swot.json') as data_file:    
#         data = json.load(data_file)
#     main(data)
#     print('--- %s seconds ---' % (time.time() - start_time))