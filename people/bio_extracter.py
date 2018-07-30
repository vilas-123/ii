import json
import logging
import traceback
import gearman

from pprint import pformat
from collections import OrderedDict
from requests import Session
from bs4 import BeautifulSoup
from common.network_IO_requests import Helper

# from people.web_scraper import scrap_query

logging.basicConfig(format='%(asctime)s : %(lineno)d : %(levelname)s : %(message)s', level=logging.CRITICAL)


class BioExtractor(Helper):
    def __init__(self):
        super(BioExtractor, self).__init__()
        try:
            self.synonyms = json.load(open('people/sysnonyms.json'))
            self.synonyms = [i for sublist in self.synonyms.values() for i in sublist]
        except IOError:
            logging.warn("File Not Found: people/sysnonyms.json")
            self.synonyms = []

        # self.session_dict = self.get_session_dict()
        self.source_list = OrderedDict([
                ('twitter_id', self.get_twt_bio),
                ('linkedin', self.get_link_bio)
        ])
        self.twt_headers = OrderedDict({
                'authority': 'twitter.com',
                'path': '/rvenk',
        })

        self.common_headers = OrderedDict({
                'method': 'GET',
                'scheme': 'https',
                'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
                'accept-encoding': 'gzip, deflate, br',
                'accept-language': 'en-US,en;q=0.9',
                'cache-control': 'max-age=0',
                'upgrade-insecure-requests': '1',
                'user-agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/64.0.3282.140 Safari/537.36',
            })

        self.gm_client = gearman.GearmanClient(['localhost:4730'])
        self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
        self.gm_worker.register_task('hobby_extract', self.start)

    # def get_session_dict(self):
    #
    #     twt_session = Session()
    #     twt_headers = OrderedDict({
    #             'authority': 'twitter.com',
    #             'path': '/rvenk',
    #     })
    #     twt_session.headers.update(twt_headers)
    #
    #     common_session = Session()
    #     common_session.headers.update(common_headers)
    #
    #     session_dict = {
    #                         'twitter': twt_session,
    #                         'linkedin': common_session,
    #                         'google': common_session,
    #                         'yahoo': common_session,
    #                         'bing': common_session,
    #                         'ddg': common_session
    #                     }
    #
    #     return session_dict

    def get_twt_bio(self, twt_id):
        # session = self.session_dict['twitter']
        try:
            if 'https://' in twt_id:
                twt_id = twt_id[20:]
            url = 'https://twitter.com/{}'
            self.twt_headers.update({'path': twt_id})
            _, status_code, req = self.requestHandler('twitter', url.format(twt_id), timeout=20, headers = self.twt_headers)
            # session.headers.update({'path': twt_id})
            # req = session.get(url.format(twt_id), timeout=20)
            soup = BeautifulSoup(req, 'html.parser')
            bio = soup.find('p', {'class': 'ProfileHeaderCard-bio'})
            if bio:
                bio = bio.text
        except Exception as e:
            logging.error(e)
            print traceback.format_exc()
            bio = None
        return bio

    def get_link_bio(self, linkedin_id):
        try:
            pass
        except Exception as e:
            logging.error(e)
        return None

    # def get_goog_bio(self, query):
    #     session = self.session_dict['google']
    #     art_list = scrap_query('google', session, query)
    #     return art_list
    #
    # def get_yahoo_bio(self, query):
    #     session = self.session_dict['yahoo']
    #     art_list = scrap_query('yahoo', session, query)
    #     return art_list
    #
    # def get_bing_bio(self, query):
    #     session = self.session_dict['bing']
    #     art_list = scrap_query('bing', session, query)
    #     return art_list
    #
    # def get_ddg_bio(self, query):
    #     session = self.session_dict['ddg']
    #     art_list = scrap_query('ddg', session, query)
    #     return art_list

    def make_payload(self, profile):
        profile_id = str(profile['_id'])

        payload = {}
        company = profile['info']['profile']['company']
        company = ' '.join([word for word in company.split() if word.lower() not in self.synonyms])
        payload['company'] = company
        payload['name'] = profile['info']['profile']['name']
        payload['bio_list'] = []

        for source in self.source_list:
            bio = ''
            bio_list = []  # for storing articles scraped from search engines
            logging.info('Getting bio for - {} from - {}'.format(payload['name'], source))
            try:
                source_id = profile['info']['contact'].get(source, '')

                if source_id:
                    if source == 'linkedin':
                        bio = profile['info']['profile'].get('exec_summary', '')
                    elif source == 'twitter_id':
                        source_id = source_id[0]
                    if not bio:
                        bio = self.source_list[source](source_id)
                elif source not in ['twitter_id', 'linkedin']:
                    query = payload['name'] + ' from ' + payload['company']
                    bio_list = self.source_list[source](query)

                if bio:
                    logging.info('Bio successfully retrieved form - {}'.format(source))
                    logging.debug('Bio for {}'.format(payload['name']))
                    logging.debug(pformat(bio))
                    payload['bio_list'].append(bio)
                elif bio_list:
                    logging.info('Bio successfully retrieved form - {}'.format(source))
                    logging.debug('Bio for {}'.format(payload['name']))
                    logging.debug(pformat(bio_list))
                    payload['bio_list'].extend(bio_list)
                else:
                    logging.info('Bio not retrieved from - {}'.format(source))

            except KeyError:
                logging.error('Key :[info][contact][{}] not found for Objectid({})'.format(source, profile_id))
                print traceback.format_exc()
                logging.info('+'*60+'\n')
                source_id = None
            except Exception as e:
                logging.error('Error! '+e.message)
                print traceback.format_exc()
                logging.info('+'*60+'\n')
        return payload

    def start(self, gearman_worker, gearman_job):
        profile = json.loads(gearman_job.data)
        payload = self.make_payload(profile)

        logging.debug('Payload for {}'.format(payload['name']))
        logging.debug(pformat(payload))

        logging.info('Calling worker..')
        job_req = self.gm_client.submit_job('_hobby_extract', json.dumps(payload))

        res_dict = json.loads(job_req.result)
        logging.debug('Hobbies for {}'.format(payload['name']))
        logging.debug(pformat(res_dict['hobbies']))
        self.check_request_status(job_req)

        return json.dumps(res_dict)

    def check_request_status(self, job_request):
        if job_request.complete:
            logging.info('{}: Job Completed!'.format(job_request.job.unique))
            logging.info('+'*60+'\n')
        elif job_request.timed_out:
            logging.info('{}: Job timed out!'.format(job_request.unique))
            logging.info('+'*60+'\n')


if __name__ == '__main__':
    bio_extractor = BioExtractor()
    logging.info('Bio Extractor now online')
    bio_extractor.gm_worker.work()
