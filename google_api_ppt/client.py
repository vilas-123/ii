import gearman
import json
import time

def check_request_status(job_request):
    if job_request.complete:
        print "Job %s finished!  Result: %s - %s" % (job_request.job.unique, job_request.state, job_request.result)
    elif job_request.timed_out:
        print "Job %s timed out!" % job_request.unique
    elif job_request.state == JOB_UNKNOWN:
        print "Job %s connection failed!" % job_request.unique

start_time = time.time()       
gm_client = gearman.GearmanClient(['localhost:4730'])
job_list=list()
file_name ='facebook inc'
# file_name ='genpact limited'
# file_name ='tata consultancy services ltd'
# file_name ='oracle corporation'

json_data = {"presentation_id":"","file_name":file_name+' nisha',"tab":"overview"}
with open('ppt_json_file/'+file_name+'_overview.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"finance"}
with open('ppt_json_file/'+file_name+'_financial.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"swot"}
with open('ppt_json_file/'+file_name+'_swot.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"strategy"}
with open('ppt_json_file/'+file_name+'_strategy.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"ict"}
with open('ppt_json_file/'+file_name+'_ict.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"people"}
with open('ppt_json_file/'+file_name+'_people.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"recent_development"}
with open('ppt_json_file/'+file_name+'_recent.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"vendor_landscape"}
with open('ppt_json_file/'+file_name+'_vendor.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

json_data = {"presentation_id":"","file_name":file_name,"tab":"geography_presence"}
with open('ppt_json_file/'+file_name+'_geography.json') as file_data: json_data.update({"ppt_data":json.load(file_data)})
job_list.append(json_data)

presentation_id = ''
company_name=''
for json_data in job_list:
    if presentation_id :
        json_data.update({"presentation_id":presentation_id})
    print (json_data.get('tab'),'+++++++++++',json_data.get('presentation_id'))
    try:
        response = gm_client.submit_job("google_api_pptx", json.dumps(json_data))
        result = json.loads(response.result)
        presentation_id = result.get('presentation_id','').encode("utf-8")
    except Exception:
        pass
    
# response = gm_client.submit_job("pptx", json.dumps(json_data))
# # check_request_status(response)
# print response.result
response = json.loads(response.result)
presentationId = response.get('presentation_id','')
company_name = response.get('company_name','')
if presentationId and company_name:
    json_data = {"presentation_id":presentationId,"tab":"download","file_path":'/sample_ppt/'+company_name+'pptx'}
    response = gm_client.submit_job("google_api_pptx", json.dumps(json_data))
    if response:
        print ("Downloaded......")
        
print('--- %s seconds ---' % (time.time() - start_time))    
