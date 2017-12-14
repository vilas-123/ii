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

def filterSwotData(value_list,word_limit=700):
    data_list = [each.get('Description') for each in value_list]
    data_list.sort(key = lambda s: len(s))
    data_list = Common.dataRowByWordLimit(data_list,word_limit)
    return data_list

def addSwotDataToSlide(presentationId,filtered_swot_data,requests,background_image,insertionIndex,sourcelink,content_background_image):

    if filtered_swot_data:
        slideId,slide_titleId = gen_uuid(),gen_uuid()
        title = 'SWOT Analysis'
        requests = Common.addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title)
        
        slideId2,slide_titleId2,slide_bodyId2 = gen_uuid(),gen_uuid(),gen_uuid()
        insertionIndex += 1
        requests = Common.addContentSlide(requests,slideId2,slide_titleId2,slide_bodyId2,insertionIndex,title,content_background_image)
        # import pdb;pdb.set_trace()
        shapeId_dict = dict()
        textboxId_dict = dict()

        for i in ['s','w','o','t']:
            transform = dict()
            size = {'width': {'magnitude': 338,'unit': 'PT'}, 'height': {'magnitude':139,'unit': 'PT'}}
            txt_box_size = {'width': {'magnitude': 290,'unit': 'PT'}, 'height': {'magnitude':110,'unit': 'PT'}}
            
            if i == 's':
                transform = {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 89,'unit': 'PT' }
                txt_box_transform = transform
                rgbColor = {'red': 0.66,'green': 0.66,'blue': 0.66}
            if i == 'w':
                transform = {'scaleX': 1, 'scaleY': 1,'translateX': 361,'translateY': 89, 'unit': 'PT'}
                txt_box_transform = {'scaleX': 1, 'scaleY': 1,'translateX': 410,'translateY': 89, 'unit': 'PT'}
                rgbColor = {'red': 0.21, 'green': 0.47,'blue': 0.86}
            if i == 'o':
                transform = {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 229,'unit': 'PT' }
                txt_box_transform =  {'scaleX': 1, 'scaleY': 1,'translateX': 22,'translateY': 255,'unit': 'PT' }
                rgbColor = {'red': 0.87,'green': 0.46,'blue': 0}
            if i == 't':
                transform = {'scaleX': 1, 'scaleY': 1,'translateX': 361,'translateY': 229, 'unit': 'PT'}
                txt_box_transform =  {'scaleX': 1, 'scaleY': 1,'translateX': 410,'translateY': 255,'unit': 'PT' }
                rgbColor = {'red': 0.60,'green': 0.80,'blue': 0.20}
                
            shapeId,textboxId = gen_uuid(),gen_uuid()
            shapeId_dict.update({i:textboxId})
            requests.append({
                'createShape': {
                    'objectId': shapeId,
                    'shapeType': 'RECTANGLE',
                    'elementProperties': {'pageObjectId': slideId2,'size': size,'transform': transform
                    }
                }
            })

            requests.append({
                "updateShapeProperties": {
                    "objectId": shapeId,
                    "shapeProperties":{"shapeBackgroundFill": {'solidFill': {'color': {'rgbColor': rgbColor}}}},
                    "fields": "shapeBackgroundFill",
              }})            
            requests.append({
                'createShape': {
                    'objectId': textboxId,
                    'shapeType': 'TEXT_BOX',
                    'elementProperties': {'pageObjectId': slideId2,'size': txt_box_size,'transform': txt_box_transform}
                }
            })
        for key,value_list in filtered_swot_data.items():
            if key and value_list:
                objectId = shapeId_dict.get(key)
                swot_txt = '''
'''.join(value_list)

                if swot_txt:
                    swot_txt = swot_txt.rstrip()
                    requests.append({'insertText':{ 'objectId': objectId,'text':swot_txt.encode("utf-8")}})    
                    requests.append({'updateTextStyle': {
                        'objectId': objectId,
                        'style': {
                            "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}},
                            'fontSize': {'magnitude': 8,'unit': 'PT'}},
                        'textRange': {'type': 'ALL'},
                        'fields': 'fontSize,foregroundColor'
                    }})
                    requests.append({
                        'createParagraphBullets': {
                            'objectId': objectId,
                            'textRange': {'type': 'ALL' },
                            'bulletPreset': 'BULLET_ARROW_DIAMOND_DISC'
                        }
                    })

        e_size = {"width": {"magnitude": 120,"unit": "PT"},"height": {"magnitude":120,"unit": "PT"}}
        e_transform={"scaleX": 1,"scaleY": 1,"translateX": 300,"translateY": 168,"unit": "PT"}
        ellipseId = gen_uuid()
        requests.append({
                'createShape': {
                    'objectId': ellipseId,
                    'shapeType': 'ELLIPSE',
                    'elementProperties': {'pageObjectId': slideId2,'size': e_size,'transform': e_transform }
                }
            })
        e_shapeProperties = {
              "shapeBackgroundFill": {
                "propertyState": "NOT_RENDERED",
                "solidFill": {
                    "color": {"rgbColor": {"red": 1,"green": 1,"blue": 1}},
                    "alpha": 1
                }
              },
              "outline": {
                "outlineFill": {
                  "solidFill": {
                    "color": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}},
                    "alpha": 1
                  }
                },
                "weight": { "magnitude": 1,"unit": "PT"},
                "dashStyle": "SOLID"
              },
              "contentAlignment": "MIDDLE"
            }       
        requests.append({
                "updateShapeProperties": {
                    "objectId": ellipseId,
                    "shapeProperties":e_shapeProperties,
                    "fields": "shapeBackgroundFill,outline,contentAlignment",
              }})
        
        requests.append({'insertText':{ 'objectId': ellipseId,'text':"S   W O   T"}})
        requests.append({'updateTextStyle': {
            'objectId': ellipseId,
            'style': {
                "foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}},
                'bold': True,
                'fontSize': {'magnitude': 28,'unit': 'PT'}
            },
            'textRange': {'type': 'ALL'},
            'fields': 'bold,fontSize,foregroundColor'
        }})
        
        requests = Common.addAOV(requests,gen_uuid(),slideId2)
        if sourcelink : requests = Common.addSourcelink(requests,gen_uuid(),slideId2,sourcelink)
        
    return requests

def main(service_slides,data,presentationId,requests,background_image,sourcelink,content_background_image):
    print('------------Adding SWOT Slide')
    
    if service_slides and data and presentationId:
        swot_data = data.get('swot',{})
        filtered_swot_data = dict()
        if swot_data:
            for key in ["strengths_summarized", "weaknesses_summarized","opportunities_summarized","threats_summarized"]:
                value_list = swot_data.get(key,[])                
                if value_list: filtered_swot_data.update({key[0] :filterSwotData(value_list)})
        
        # print(json.dumps(filtered_swot_data))
        if filtered_swot_data:
            presentation = service_slides.presentations().get(presentationId=presentationId).execute()
            insertionIndex = len(presentation.get('slides'))
            print (insertionIndex)
            print ('The presentation contains {} slides:'.format(insertionIndex))
            print('Request- 1')                       
            requests = addSwotDataToSlide(presentationId,filtered_swot_data,requests,background_image,insertionIndex,sourcelink,content_background_image)
            
    return requests

# if __name__ == '__main__':   
#     start_time = time.time()
#     with open('swot.json') as data_file:    
#         data = json.load(data_file)
#     main(data)
#     print('--- %s seconds ---' % (time.time() - start_time))