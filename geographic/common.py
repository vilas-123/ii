import pycountry
from unidecode import unidecode
def getCountryDetails(country_code):
    pycountry_country_details = ''
    try:
        if len(country_code)== 2 :
            pycountry_country_details = pycountry.countries.get(alpha_2 = country_code)	
        elif len(country_code)== 3 :	
            pycountry_country_details = pycountry.countries.get(alpha_3 = country_code)
    except Exception as e:
        pass
    
    if len(country_code) > 3 :
        try:
            pycountry_country_details = pycountry.countries.get(official_name = country_code)
        except Exception as e:
            try:
                pycountry_country_details = pycountry.countries.get(name = country_code)
            except Exception as f:
                pass
    
    continent_name = ''; country_name = '';country_official_name = '';country_code=''			
    if pycountry_country_details :               
        country_code = pycountry_country_details.alpha_2
        if 'continent' in dir(pycountry_country_details): continent_name = Country(pycountry_country_details.alpha_2).continent.name
        if 'name' in dir(pycountry_country_details): country_name = pycountry_country_details.name
        if 'official_name' in dir(pycountry_country_details):country_official_name = pycountry_country_details.official_name
    
    return {"continent" : continent_name,'country':country_name,'country_official_name':country_official_name,'country_code' : country_code }         

def unidecodeCheck(data):
    if isinstance(data,unicode): data = unidecode(data)
    return data