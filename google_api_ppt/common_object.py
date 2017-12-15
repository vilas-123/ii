from apiclient import errors
import requests
import os
from apiclient.http import MediaFileUpload

def addTitleSlide(requests,slideId,slide_titleId,background_image,insertionIndex,title):
    
    if slideId and slide_titleId and insertionIndex and title:   
        requests.append({
                            'createSlide': {
                            'objectId': slideId,
                            'insertionIndex': insertionIndex,
                            'slideLayoutReference': {'predefinedLayout': 'SECTION_HEADER'},
                            'placeholderIdMappings':[{'objectId': slide_titleId,'layoutPlaceholder':{'type':'title','index':0}}]}
                        })
        if background_image:
            requests.append({
                'updatePageProperties': {
                  'objectId': slideId,
                  'pageProperties': {'pageBackgroundFill': {'stretchedPictureFill': {'contentUrl': background_image}}},
                  'fields': 'pageBackgroundFill'
                }
            })
            
        requests.append({'insertText':{'objectId': slide_titleId,'text':title}})
        requests.append({'updateTextStyle': {
            'objectId': slide_titleId,
            'style': {"foregroundColor": {"opaqueColor": {"rgbColor": {"red": 0.99607843,"green": 0.99607843,"blue": 0.99607843}}}},
            'fields': 'foregroundColor'
        }})
    return requests

def addContentSlide(requests,slideId,slide_titleId,slide_bodyId,insertionIndex,title,background_image):
    if slideId and slide_titleId and slide_bodyId and insertionIndex and title:
        requests.append({
            'createSlide': {
                'objectId': slideId,
                'insertionIndex': insertionIndex,
                'slideLayoutReference': {'predefinedLayout': 'TITLE_AND_BODY'},
                'placeholderIdMappings':[
                    {'objectId': slide_titleId,'layoutPlaceholder':{'type':'title','index':0}},
                    {'objectId': slide_bodyId,'layoutPlaceholder':{'type':'body','index':0}}
                ]
            }})
        if background_image:
            requests.append({
                'updatePageProperties': {
                  'objectId': slideId,
                  'pageProperties': {'pageBackgroundFill': {'stretchedPictureFill': {'contentUrl': background_image}}},
                  'fields': 'pageBackgroundFill'
                }
            })
        requests.append({'insertText':{'objectId': slide_titleId,'text':title}})
        requests.append({'updateTextStyle': {
            'objectId': slide_titleId,
            'style': {
                'foregroundColor': {"opaqueColor": {"rgbColor": {"red": 0.27,"green": 0.51,"blue": 0.71}}},
                'fontSize': {'magnitude': 22,'unit': 'PT'},                
                'bold': True
                },
            'textRange': {'type': 'ALL'},
            'fields': 'fontSize,foregroundColor,bold'
        }})
    
    return requests

def addAOV(requests,shapeId,slideId):
    if requests and shapeId and slideId:
        requests.append({
            'createShape': {
                'objectId': shapeId,
                'shapeType': 'TEXT_BOX',
                'elementProperties': {
                    'pageObjectId': slideId,
                    'size': {'width': {'magnitude': 680,'unit': 'PT'}, 'height': {'magnitude':20,'unit': 'PT'}},
                    'transform': {'scaleX': 1,'scaleY': 1,'translateX': 22,'translateY': 380,'unit': 'PT'}
                }
            }
        })
        requests.append({'insertText':{'objectId': shapeId,'text':'Analyst POV : '}})
        requests.append({'updateTextStyle': {
                        'objectId': shapeId,
                        'style': {'foregroundColor': {'opaqueColor': {'rgbColor': {'red': 1.0,'green': 1.0,'blue': 1.0}}},
                            'bold': False,
                            'fontSize': {'magnitude': 8,'unit': 'PT'}
                        },
                        'textRange': {'type': 'ALL'},
                        'fields': 'fontSize'
                    }})
    return requests

def addSourcelink(requests,shapeId,slideId,sourcelink):
    if requests and shapeId and slideId and sourcelink:
        requests.append({
            'createShape': {
                'objectId': shapeId,
                'shapeType': 'TEXT_BOX',
                'elementProperties': {
                    'pageObjectId': slideId,
                    'size': {'width': {'magnitude': 60,'unit': 'PT'}, 'height': {'magnitude':20,'unit': 'PT'}},
                    'transform': {'scaleX': 1,'scaleY': 1,'translateX': 640,'translateY': 370,'unit': 'PT'}
                }
            }
        })
        requests.append({'insertText':{'objectId': shapeId,'text':'Source-link'}})
        requests.append({'updateTextStyle': {
                        'objectId': shapeId,
                        'style': {                        
                            'link': {'url': sourcelink },
                            'bold': False,
                            'fontSize': {'magnitude': 8,'unit': 'PT'}
                        },
                        'textRange': {'type': 'ALL'},
                        'fields': 'link,fontSize'
                    }})

    return requests

def dataRowByWordLimit(data_list,word_limit):
    count = 0
    new_list =[]
    for index,each in enumerate(data_list):
        count += len(each)
        if count > word_limit and index > 0 : break           
        new_list.append(each)
    if len(new_list)==1 :
        if len(new_list[0]) > word_limit:
            new_list[0]= dynamic_data(new_list[0],word_limit)
            
    return new_list

def dynamic_data(para,limit):
    if len(para) > limit :
        para_list = para.split(".")
        text =""
        if len(para_list) > 1 :
            new_para =""
            para_list_len =[len(sent) for sent in para_list]
            c=0
            index = 0
            for i in para_list_len:
                c += i
                if c > limit: break
                new_para += para_list[index]+". "
                index +=1
            para = new_para
    return para

def chunklist_by_wordlimit(element_list,max_word = 1900,max_rows = 8):
    new_list = [[]]
    count=0
    row = 0
    for element in element_list:
        if len(element) > max_word:continue
        count += len(element)
        row +=1
        if count <=max_word and row < max_rows : new_list[-1].append(element)
        else :
            new_list.append([element])
            count = len(element)
            row = 0
    return new_list
    
def downloadImage(url,image_directory):
    image_path = ""
    try:
        if url:
            download_path = os.path.basename(url.encode("utf-8"))
            download_path = image_directory + '/' + download_path
            
            with open(download_path, 'wb') as imageFile:
                imageFile.write(requests.get(url).content)
            image_path = download_path
    except Exception:
        pass

    return image_path

def imageUpload_old(access_token,service_drive,url,fullName,image_directory='',result='',):    
    if access_token and service_drive and url and fullName :
        images_lst = ['../web/images/icon-person1.png','images/icon-person1.png','../web/images/background_image_1.png','../web/images/background_image_2.png','../web/images/background_image_3.png']
        try:        
            if url not in images_lst: image_url = downloadImage(url,image_directory)
            else : image_url = url           
            if (not result and url in images_lst ) or (result and  url not in images_lst):
                file_metadata = {'name': fullName.replace(' ', '_').lower(),'mimeType': 'image/jpeg'}
                media = MediaFileUpload(image_url,resumable=True)
                response = service_drive.files().create(body=file_metadata,media_body=media,fields='id').execute()
                imageId = response.get('id')
                if imageId :
                    result = '%s&access_token=%s' %(service_drive.files().get_media(fileId=imageId).uri,access_token)                                
                    print('Request- 2')
        except Exception:
            print ("ERROR in Image Download : \n",url)           
            pass    
    return result


def imageUpload(access_token,service_drive,url,fullName,image_directory='',result='',):
    if access_token and service_drive and url and fullName :
        images_lst = ['images/icon-person1.png']
        try:        
            if url and url in images_lst: image_url = result
            else: image_url = url
        except Exception:
            print ("ERROR in Image Download : \n",url)           
            pass    
    return result

def retrieve_all_files(service):
    """Retrieve a list of File resources.
  
    Args:
      service: Drive API service instance.
    Returns:
      List of File resources.
    """
    result = []
    page_token = None
    while True:
        try:
            param = {}
            if page_token: param['pageToken'] = page_token
            files = service.files().list(**param).execute()
      
            result.extend(files['items'])
            page_token = files.get('nextPageToken')
            if not page_token:break
        except errors.HttpError, error:
          print 'An error occurred: %s' % error
          pass
    return result

def download_ppt(access_token,service_drive,fileId):
    # print(service_drive.files().get_media(fileId=fileId).uri )
    result = '%s&Authorization: Bearer %s' %(service_drive.files().get_media(fileId=fileId).uri,access_token)
    print(result)
    # result = 'https://www.googleapis.com/drive/v3/files/'+fileId+'?alt=media&Authorization: Bearer=AIzaSyC6e4QPHD1aCpmo5voRhl8q_pPLk5OZWAA'
    # print(result)
    return result
    
# def partial(total_byte_len, part_size_limit):
#     s = []
#     for p in range(0, total_byte_len, part_size_limit):
#         last = min(total_byte_len - 1, p + part_size_limit - 1)
#         s.append([p, last])
#     return s
# 
# 
# 
# def GD_download_file(access_token,service, file_id):
#   download_url = download_ppt(access_token,service,fileId)
#   total_size = 
#   s = partial(total_size, 100000000) # I'm downloading BIG files, so 100M chunk size is fine for me
#   originalFilename = drive_file.get('originalFilename')
#   filename = '/home/nisha/Desktop/tata/tata/google_api_ppt/vendor.pptx'
#   if download_url:
#       with open(filename, 'wb') as file:
#         for bytes in s:
#           headers = {"Range" : 'bytes=%s-%s' % (bytes[0], bytes[1])}
#           resp, content = service._http.request(download_url, headers=headers)
#           if resp.status == 206 :
#                 file.write(content)
#                 file.flush()
#           else:
#             print 'An error occurred: %s' % resp
#             return ''
#       return filename
#   else:
#     return ''