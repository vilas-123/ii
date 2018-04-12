import json
import pickle
import logging
from pprint import pformat
from nltk.stem import WordNetLemmatizer

import gearman

logging.basicConfig(format='%(asctime)s : %(levelname)s : %(message)s', level=logging.CRITICAL)


class HobbyExtract(object):
    def __init__(self):
        try:
            self.lemma = WordNetLemmatizer()

            self.black_listed_hobbies = []
            try:
                for line in open('people/hobby_blacklist.txt'):
                    self.black_listed_hobbies.append(line.strip())
                    _black_list = []
                    for word in self.black_listed_hobbies:
                        # lemma.lemmatize('directions', 'v') gives 'directions'
                        # lemma.lemmatize('direction') gives 'direction'
                        _word = self.lemma.lemmatize(word, 'v')
                        _word = _word if _word != word else self.lemma.lemmatize(word)
                        _black_list.append(_word)
                    self.black_listed_hobbies = _black_list
            except IOError:
                logging.warn('File: hobby_blacklist.txt not found -- Blacklist empty!')

            self.gm_worker = gearman.GearmanWorker(['localhost:4730'])
            self.gm_worker.register_task('_hobby_extract', self.get_hobbies)
            self.gm_client = gearman.GearmanClient(['localhost:4730'])
        except Exception:
            import traceback; traceback.format_exc()
            logging.debug('Oh no')

    def get_hobbies(self, gearman_worker, gearman_job):
        logging.info('insdie get_hobbies function')
        profile = pickle.loads(gearman_job.data)
        res_dict = {}

        logging.info('Getting Hobbies for {}'.format(profile['name']))
        try:
            bio_list = profile['bio_list']
            job_req = self.gm_client.submit_job('tata_spacy_hobby_extract', json.dumps(bio_list))
            hobbies = json.loads(job_req.result)
        except Exception as e:
            logging.error(e)
            import traceback
            print traceback.format_exc()

        hobbies = [hobby for sublist in hobbies for hobby in sublist if hobby]

        self.black_listed_hobbies.append(profile['name'].lower())
        self.black_listed_hobbies.extend(profile['name'].lower().split())
        self.black_listed_hobbies.append(profile['company'].lower())
        self.black_listed_hobbies.extend(profile['company'].lower().split())

        # self.black_listed_hobbies = [self.lemma.lemmatize(word, 'v') for word in self.black_listed_hobbies]

        # Removing duplicates in the hobbies list and removing blacklisted words..
        # not using set() to maintain ordering in list
        _hobbies = []
        for word in hobbies:
            _word = self.lemma.lemmatize(word, 'v')
            _word = _word if _word != word else self.lemma.lemmatize(word)

            for w in _word.split():
                _w = self.lemma.lemmatize(w, 'v')
                _w = _w if _w != w else self.lemma.lemmatize(w)
                if _w not in self.black_listed_hobbies:
                    break
            else:
                continue

            _word_temp = [www for www in _word.split() if www not in self.black_listed_hobbies]
            if not _word_temp:
                continue
            if (_word not in _hobbies) and (_word not in self.black_listed_hobbies):
                _hobbies.append(_word)

        hobbies = _hobbies

        res_dict['hobbies'] = hobbies
        res_dict['name'] = profile['name']
        res_dict['company'] = profile['company']

        if hobbies:
            logging.info('Hobbies successfully retrieved')
            logging.debug('Hobbies for - {} --'.format(profile['name']))
            logging.debug(pformat(res_dict['hobbies']))
        else:
            logging.info('No hobbies found')

        logging.info('+'*60+'\n')
        return pickle.dumps(res_dict)


if __name__ == '__main__':
    logging.info('Hobbies extractor online ...')
    extractor = HobbyExtract()
    extractor.gm_worker.work()
