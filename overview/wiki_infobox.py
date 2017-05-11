from bs4 import BeautifulSoup
import urllib2
import json
import sys
import re


class wikiSummary(object):

    def parse_data(self, data):
        data = str(data).strip().encode('ascii', 'replace')
        data = data.replace('?', ' ')
        data = re.sub('\[\d+|\]', '', data)
        return data

    def get_info(self):
        company = "oracle corporation"
        if ' ' in company:
            company = company.replace(' ', '_')

        # site= "http://en.wikipedia.org/wiki/Aldi"
        site= "http://en.wikipedia.org/wiki/" + company
        hdr = {'User-Agent': 'Mozilla/5.0'}
        req = urllib2.Request(site, headers=hdr)
        page = urllib2.urlopen(req)
        soup = BeautifulSoup(page.read(), 'lxml')
        table = soup.find('table', class_='infobox vcard')
        result = {}
        exceptional_row_count = 0
        if table is None:
            print "No result found"
        else:
            for tr in table.find_all('tr'):
                if tr.find('th'):
                    result[self.parse_data(tr.find('th').text)] = self.parse_data(tr.find('td').text)
                    # result[tr.find('th').text] = tr.find('td').text
                else:
                    # the first row Logos fall here
                    exceptional_row_count += 1
            if exceptional_row_count > 1:
                print 'WARNING ExceptionalRow>1: ', table

        print result

        with open('data.json', 'w') as f:
            json.dump(result, f)

if __name__ == '__main__':
    reload(sys)
    sys.setdefaultencoding('utf-8')

    obj = wikiSummary()
    obj.get_info()