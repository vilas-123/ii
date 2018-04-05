from pymongo import MongoClient
import traceback
import json
import regex
import logging

logging.basicConfig(format='%(pathname)s : %(levelname)s : %(lineno)s : %(message)s', level=logging.INFO)
with open("./web/config.json","r") as config_file:
    config = json.load(config_file)
if config["mongo_security_flag"]:
    mongo_client = MongoClient("mongodb://tata_editor:24#XqzjqGmUdudTgpuqy_Qhh1!@127.0.0.1:27017/?authSource=users_db")
else:
    mongo_client = MongoClient()
heatmap_excel_collection = mongo_client["tata_company_data"]["tata_heatmap_excel_collection"]

# word_maps = json.load(open('word_mappings.json'))
word_maps = {"sites": "locations", "site": "locations"}
word_maps_keys = word_maps.keys()

op_word_mapping = {
    # 'counts_list': ['no of', 'no.of', 'no. of', 'number of', 'how many', 'count'],
    #
    # 'total_list': ['total', 'total of'],
    #
    # 'group_list': ['by', 'each', 'every', 'wise', 'group by'],
    #
    'and_greater': [
        'minimum', 'minimum of', 'min', 'min of', 'grtr', 'greater',
        'and greater', 'greater than', 'greater thn', 'hghr', 'higher',
        'higher thn', 'higher than', 'more than', 'more thn', 'above', 'abov',
        'not below', 'not lesser than', 'not less than'
    ],

    'or_greater': [
        'or greater', 'or more', 'or above', 'or abov', 'or higher',
        # 'and abov', 'and higher', 'and above'
    ],

    'and_lesser': [
        'within', 'less than', 'not grtr than', 'not grtr thn',
        'not greater than', 'not greater thn', 'lower', 'lower thn',
        'not higher than', 'maximum', 'max', 'below', 'upto', 'up to', 'under',
        'till', 'not above', 'not abov', 'not more than', 'not more thn',
        'and less'
    ],

    'or_lesser': [
        'or lesser', 'and lesser', 'and below', 'or below', 'or less',
    ],

    # 'whoare': ['names of', 'name of', 'who are', 'who r', 'list of', 'who is ', 'whos']
}

_dict = {}
for op in op_word_mapping:
    for i in op_word_mapping[op]:
        _dict[i] = op
op_word_mapping = _dict

icp_products = [
    "internet", "mss", "hosting", "ethernet", "gvpn", "mmx", "move", "sd wan",
    "ucaas", "ghcc", "gsip", "izo wan"
]

region = ["europe", "india", "americas", "apac", "mecaa", "india"]

industry = {
    "Information Technology": ['information technology'],
    "Manufacturing": ['manufacturing'],
    "It Enabled Services (ites)": ['it enabled services (ites)', 'ites', 'it enabled services'],
    "Financial": ['financial'],
    "Professional": ['professional'],
    "Hospitality & Travel": ['hospitality', 'travel'],
    "Construction, Infrastructure & Real Estate": ['construction', 'infrastructure ', 'real estate'],
    "Trade, Retail, Logistics": ['trade', 'retail', 'logistics', 'logistic'],
    "Engineering company / Utility": ['engineering company', 'engineering', 'utility'],
}


def make_filter(geo_spans, op_list, query, mongo_query_filters):
    """
    geo_spans example:
    [('global_footprint', (90, 105)), ('client_sites', (128, 137))]

    op_list example:
    [('and_greater', (107, 116), 150), ('or_lesser', (121, 129), 180)]
    """
    op_type = {
            'and_greater': '$gte',
            'or_greater': '$gte',
            'and_lesser': '$lte',
            'or_lesser': '$lte'
    }
    i = 0
    while geo_spans and op_list:
        # if len(geo_spans) == 1 and not op_list:
        #     pass
        if len(op_list) == len(geo_spans):
            op_list = [(op[0], op[-1]) for op in op_list]
            geo_spans = [geo[0] for geo in geo_spans]
            tmp = zip(geo_spans, op_list)
            for i in tmp:
                mongo_query_filters[i[0]] = {op_type[i[1][0]]: i[1][1]}
            # field_op_map.extend(zip(geo_spans, op_list))
            geo_spans = []
            op_list = []
        elif op_type[op_list[i][0]] == op_type[op_list[i+1][0]]:
            # field_op_map.append((geo_spans[0][0], (op_list[0][0], op_list[0][-1])))
            mongo_query_filters[geo_spans[0][0]] = {op_type[op_list[0][0]]: op_list[0][-1]}
            geo_spans.pop(0)
            op_list.pop(0)
        else:
            start_ind = min(geo_spans[i][1][0], op_list[i][1][0], op_list[i+1][1][0])
            end_ind = max(geo_spans[i][1][0], op_list[i][1][0], op_list[i+1][1][0])
            tag = geo_spans[i][0]

            match = ''

            if tag == 'client_sites':
                match = regex.search(r'\blocations?\b', query[start_ind:end_ind])
            elif tag == 'global_footprint':
                match = regex.search(r'\bfootprints?\b|\bcountry\b|\bcountries\b', query[start_ind: end_ind])

            if match:
                # field_op_map.append((geo_spans[0][0], (op_list[0][0], op_list[0][-1])))
                mongo_query_filters[geo_spans[0][0]] = {op_type[op_list[0][0]]: op_list[0][-1]}
                geo_spans.pop(0)
                op_list.pop(0)
            else:
                mongo_query_filters[geo_spans[0][0]] = {
                        op_type[op_list[0][0]]: op_list[0][-1],
                        op_type[op_list[1][0]]: op_list[1][-1]
                }
                geo_spans.pop(0)
                op_list.pop(0)
                op_list.pop(0)

def horizontal(query):
    query = query.lower()
    mongo_results = {}
    try:
        mongo_query_filters = {}

        # cleaning : sites to locations, and likewise
        for word in word_maps_keys:
            ry = regex.compile(r'(\b\L<words>\b)', words=word_maps_keys)
            query = ry.sub(lambda match: word_maps[match.group(0)], query)

        # =========================================================================

        # Extracting comparison operators like more than, less than and likewise
        op_list = []
        num_rx = regex.compile(r'(\d+)')
        op_rx = regex.compile(r'\b\L<ops>\b', ops=_dict.keys())

        def cal_back(match):
            num = num_rx.search(query[match.span()[1]:])
            if num:
                num = int(num.group())
                op_list.append((op_word_mapping[match.group()], match.span(), num))
            return match.group(0)

        query = op_rx.sub(cal_back, query)

        op_list.sort(key=lambda x: x[1][0])

        # =========================================================================

        # Check for icp products
        icp_rx = regex.compile(r'(\b\L<products>\b)', products=icp_products)
        product_list = []
        for pat in icp_rx.finditer(query):
            product_list.append([pat.span(), str(pat.group())])
        has_icp = True if product_list else False

        if has_icp:
            if len(product_list) > 1:
                start_ind = product_list[0][0][0]
                end_ind = product_list[-1][0][1]
                sub_string = query[start_ind: end_ind]

                product_list = [product[1].upper() for product in product_list]
                if 'or' in sub_string and 'and' not in sub_string:
                    icp_filter = {'$in': product_list}
                else:
                    icp_filter = {'$all': product_list}
            else:
                product_list = [product_list[0][1].upper()]
                icp_filter = {'$in': product_list}
            mongo_query_filters['icp_products'] = icp_filter

        # =========================================================================

        # Check for industry
        industry_list = []
        for _industry in industry:
            industry_rx = regex.compile(r'(\b\L<industry>\b)', industry=industry[_industry])
            for pat in industry_rx.finditer(query):
                industry_list.append([pat.span(), _industry])
        has_industry = True if industry_list else False

        if has_industry:
            # if more than one industry is mentioned the mongo query by default uses a or
            industry_list = [_industry[1] for _industry in industry_list]
            industry_filter = {'$in': industry_list}
            mongo_query_filters['industry'] = industry_filter

        # =========================================================================

        # Check for region
        region_list = []
        region_rx = regex.compile(r'(\b\L<region>\b)', region=region)
        for pat in region_rx.finditer(query):
            region_list.append(str(pat.group()))
        has_region = True if region_list else False

        if has_region:
            # if more than one region is mentioned the mongo query by default uses a or
            # region_filter = {'$in': region_list}
            region_filter = {"$regex":"|".join(region_list),"$options":"i"}
            mongo_query_filters['hq_region'] = region_filter

        # =========================================================================

        geo_spans = []

        # Check for footprint
        footprint_rx = regex.search(r'(\bfootprints?\b|\bcountry\b|\bcountries\b)', query)
        if footprint_rx:
            geo_spans.append(('global_footprint', footprint_rx.span()))
        has_footprint = True if footprint_rx else False

        # Check for sites
        sites_rx = regex.search(r'locations?', query)
        if sites_rx:
            geo_spans.append(('client_sites', sites_rx.span()))
        has_sites = True if sites_rx else False

        geo_spans.sort(key=lambda x: x[1][0])

        make_filter(geo_spans, op_list, query, mongo_query_filters)
        print mongo_query_filters
        if mongo_query_filters:
            mongo_results = list(heatmap_excel_collection.find(mongo_query_filters))
            print "horizontal result: ", len(mongo_results)
    except Exception as e:
        print "Exception in horizontal section:\n",traceback.format_exc(),e
    return mongo_results

def checkHorizontalQuery(query):
    flag = False
    try:
        query = query.lower()
        icp_rx = regex.compile(r'(\b\L<products>\b)', products=icp_products)
        icp_rx = icp_rx.search(query)
        has_icp = True if icp_rx else False

        for _industry in industry:
            industry_rx = regex.compile(r'(\b\L<industry>\b)', industry=industry[_industry])
            industry_rx = industry_rx.search(query)
            if industry_rx:
                has_industry = True
                break
        else:
            has_industry = False

        region_rx = regex.compile(r'(\b\L<region>\b)', region=region)
        region_rx = region_rx.search(query)
        has_region = True if region_rx else False

        has_flags = [has_icp, has_region, has_industry]

        if has_flags.count(True) > 1:
            flag = True

        if not flag:
            re_patterns = [
               "(companies|accounts?).+?(?:having|whom|with|which|who).+",
               "(companies|accounts?) ?(?:operating|working)? ?(?:in|from)"
            ]
            for pattern in re_patterns:
                if regex.search(pattern, query):
                    flag = True
                    break
    except Exception as e:
        print "Error in checkHorizontalQuery:\n", traceback.format_exc()
    return flag

if __name__ == '__main__':
    from pprint import pformat
    while True:
        query = raw_input('Query: ').lower()
        if query == '1':
            logging.info('Long live the federation ... ')
            break
        mongo_query_filters = horizontal(query)
        logging.debug(pformat(mongo_query_filters))
