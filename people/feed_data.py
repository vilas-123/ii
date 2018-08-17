import logging
import os
import sys
import json
import pickle
# from pprint import pformat

import gearman
from pymongo import MongoClient
from people.mongodb_query import DBQuery

with open("web/config.json","r") as f:
    config_file = json.load(f)

logging.basicConfig(format='%(pathname)s : %(levelname)s : %(lineno)s : %(message)s', level=logging.CRITICAL)

gm_client = gearman.GearmanClient(['localhost:4730'])
gm_worker = gearman.GearmanWorker(['localhost:4730'])

mongo_obj = DBQuery()
try:
    synonyms = json.load(open('people/sysnonyms.json'))
    synonyms = [i for sublist in synonyms.values() for i in sublist]
except IOError:
    logging.warn("File Not Found: people/sysnonyms.json")
    synonyms = []

if config_file["mongo_security_flag"]:
    client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
else:
    client = MongoClient()

db = client.tata_comm
profile_collection = db.tata_people_profile


def check_request_status(job_request):
    if job_request.complete:
        logging.info('{}: Job Completed!'.format(job_request.job.unique))
        logging.info('+'*60+'\n')
    elif job_request.timed_out:
        logging.info('{}: Job timed out!'.format(job_request.unique))
        logging.info('+'*60+'\n')


def checkPersonExists(name, company):
    try:
        data = profile_collection.find({'info.profile.name': name, 'info.profile.company': company})
        count = data.count()
        if count < 1:
            name = '' if not name else [word for word in name.split() if len(word) > 1][0]
            company = '' if not company else ' '.join([word for word in company.split() if word.lower() not in synonyms])

            if not name and not company:
                data = []
                count = 0
            else:
                data = profile_collection.find({
                    'info.profile.name': {'$regex': name, '$options': 'i'},
                    'info.profile.company': {'$regex': company, '$options': 'i'}
                    })
                count = data.count()
    except Exception as e:
        logging.error('Error! '+e.message)
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        except_str = str(exc_type) + ' - ' + str(fname) + ' - ' + str(exc_tb.tb_lineno)
        logging.error(except_str)
        logging.info('+'*60+'\n')
    if count < 1:
        logging.info('No records found for {} from {}'.format(name, company))
        data = []
    return data


def score_profiles(profile):
    try:
        score = 0
        if profile['info']['contact']['linkedin']:
            score += 1
        if profile['info']['contact']['twitter_id']:
            score += 1
    except Exception:
        score = -1
    return (score, profile)


def feed_data(gearman_worker, gearman_job):
    hobbies = []
    try:
        data = json.loads(gearman_job.data)
        logging.debug('name : {} : type : {}'.format(data['name'], type(data['name'])))
        logging.debug('company : {} : type : {}'.format(data['company'], type(data['company'])))
        db_data = checkPersonExists(data['name'], data['company'])
        db_data_score_list = []
        for profile in db_data:
            db_data_score_list.append(score_profiles(profile))
        profile = None if not db_data_score_list else max(db_data_score_list, key=lambda x: x[0])[1]
        if profile:
            job_req = gm_client.submit_job('hobby_extract', pickle.dumps(profile))
            res_dict = pickle.loads(job_req.result)
            if res_dict:
                hobbies = res_dict['hobbies']
            else:
                hobbies = []
            check_request_status(job_req)
        else:
            hobbies = []
    except Exception as e:
        logging.error('Error! '+e.message)
        exc_type, exc_obj, exc_tb = sys.exc_info()
        fname = os.path.split(exc_tb.tb_frame.f_code.co_filename)[1]
        except_str = str(exc_type) + ' - ' + str(fname) + ' - ' + str(exc_tb.tb_lineno)
        logging.error(except_str)
        logging.info('+'*60+'\n')

    return json.dumps(hobbies)


gm_worker.register_task('feed_data', feed_data)
gm_worker.work()
