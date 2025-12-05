import json
from urllib.parse import urlencode
import scrapy
from datetime import datetime, date, timezone
import gspread
from google.oauth2.service_account import Credentials
from scrapy import signals


class JobvisahuntSpiderSpider(scrapy.Spider):
    name = "jobvisahunt_spider"
    current_timestamp = datetime.now().strftime(f"Date %Y_%m_%d Time %Hh_%Mm")
    custom_settings = {
        'ROBOTSTXT_OBEY': False,
        'RETRY_TIMES': 10,
        'CONCURRENT_REQUESTS': 1,
        'DOWNLOAD_DELAY': 0.5,
        'HTTPCACHE_ENABLED': False,
        'HTTPCACHE_POLICY': f"jobvisahunt_scraper.middlewares.CachePolicy",
    }

    headers = {
        'accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'accept-language': 'en-PK,en;q=0.9',
        'cache-control': 'max-age=0',
        'priority': 'u=0, i',
        'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'document',
        'sec-fetch-mode': 'navigate',
        'sec-fetch-site': 'same-origin',
        'sec-fetch-user': '?1',
        'upgrade-insecure-requests': '1',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        # 'cookie': '_fbp=fb.1.1763623533269.785899719513349676; __stripe_mid=7cd068da-e370-4c41-8493-9a579249bccb8cb01d; __stripe_sid=d624494b-844f-41e5-aba7-03dab3bdb223424448',
    }
    login_headers = {
        'accept': 'application/json, text/plain, */*',
        'accept-language': 'en-PK,en;q=0.9',
        'authorization': '',
        'origin': 'https://jobvisahunt.com',
        'priority': 'u=1, i',
        'referer': 'https://jobvisahunt.com/',
        'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-site',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
    }

    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super(JobvisahuntSpiderSpider, cls).from_crawler(crawler, *args, **kwargs)
        crawler.signals.connect(spider.spider_idle, signal=signals.spider_idle)
        return spider

    def __init__(self, *args, **kwargs):
        super(JobvisahuntSpiderSpider, self).__init__(*args, **kwargs)
        json_file = {
            "type": "service_account",
            "project_id": "silken-facet-398906",
            "private_key_id": "c3af15e8e1b1e762150e5a42b52db754f78bd0e9",
            "private_key": "-----BEGIN PRIVATE KEY-----\nMIIEvAIBADANBgkqhkiG9w0BAQEFAASCBKYwggSiAgEAAoIBAQC0cxnoj7L9Znd7\ny6n4mFJvfEJVwKOB0GTyxHaIo2jmOKf2dF0Hmqkcq6PHkGwhCZGCOFuObMYf3z6x\n43WonksvdqWVP30hYrh5OdF9X6AD9uAKbw7NH9k9jb9JnY7ITXwcRn1N+y7eOw85\nUMVMY6lCWsWw/EhjBUSCeF2RijTZE2cQtzOzPz6UXNeKWK1Dzg0NuziH8q90z4sS\nKyoVd2xjDR+lg7frvUcXRTvxVDE07famN7SKhof9kdUHVIDqTvukLnJ0OrgQdcKU\nW2OdLdlnul/abQLH06jS86sn26ZCoY2x5+T2LLMMaxs1uRBeVpjxR8RTSFxzx7gd\n5bwVA9wxAgMBAAECggEACJOi8tyOCZphI5HT0TEuOkaZ7lj8Yu5pUE4Gg0Qr3d6d\nNYSk3YU1zgGZ3hTVd6fshSSE54SKHmT+P7bCHO+L8jE6hnKkBPfCZF905beRxump\nDuqytaZ/bRWyA2X5FB8PGKONQtOL3MiwvQAdJisWr6tAU7ZXm3GnGeg6+RcSuXfs\no0QRsOY34Eopcm+Znl3aTE3b/pqAK9D+PYXMsJLE2nCkstXfZi+urenfsJ2w2XOK\nz7rUJQPILfFgZT6eJjrJxt3qSQAVJ4NHYNlyUa9YMNz/55SONZ683IoLbZRE+3bR\nRQdgAHIwyo+HWVUhzQusRYbSgYMuW7VB5JACny7NxQKBgQDtIOc5bN32jZKMo9zW\n8Fmi86ApYNjXg185fELsZXvxgI8KSlpIwOnO8aQ4nFcIaqegjev6vNobGLojVtkx\narXkiA5GMDa6s2AHuklzU0Bj//ojxThM014+eGXDLx32B5XXdivBQh/Zv9qRQf1o\nlqnoBnBEDakf+lH/+XNd4UHN/QKBgQDCz3XCXhbj4EaIHIMOhbJE7v2/jmHiXvPH\nuFjsP8aAd+qLATJyb/98Z4tsRAghMmtdB4oLTVDfXcv72cttrDApMr5S+STrqmSX\nL4X06cVUe0qABrhXk5NvTZjzRi3o/hoco6+pUA6jKxTBlfhz3KRV7ESo4WdHg0A1\ng0ys6SDjRQKBgHBPZTSNm5Nq+j4iXjZvIAVN3k260PlB/5f6grf0WP/JI/Z7wMc0\nl4isaltlsNMLsNkaXuojCCpNS9vxBm2hXQUga6JSs5k53AHM+XzlsVmro43NmxzH\n/5sW6xvG9SnR7eZe0dp2tx8q/xpNZvhiY5bBderFjZTXun7CZyHPzpsBAoGAMLX1\nKQOjz5jtqe0PLBtsBuaHVlWAzjyV0jObMH+F3+ucHuPOvGSayn2NlCWyrrJPvDQ9\nZTQQ67klXzUHM8YhSLvicRbRD4hMnK0KXsHxUH1/lGGZyHQjImqRuwqqQh7/Ynff\nXYOiFVSZXQpl1HqwMLfiNyQdUflUnczV6Epmqc0CgYA6ylrmuva2JfuifgvZSiuA\nmk5IGZ+EFpQ20ANlIGWivxuRLuSNsHilLSFUAbTdASQWR/ZoKdsWeDtTGqk37D2j\nk2a4IKVjiaTGOskDWX6mDm5vpdRfjNngjXf4+rDWg+PS2jjazAShYxzbmbmSL12w\njvXXdZh1tVxTWIMOV8hYwg==\n-----END PRIVATE KEY-----\n",
            "client_email": "myfirstaccount@silken-facet-398906.iam.gserviceaccount.com",
            "client_id": "114678765617284840174",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/myfirstaccount%40silken-facet-398906.iam.gserviceaccount.com",
            "universe_domain": "googleapis.com"
        }

        scopes = ['https://www.googleapis.com/auth/spreadsheets']
        credentials = Credentials.from_service_account_info(json_file, scopes=scopes)
        gc = gspread.authorize(credentials)
        self.sheet = gc.open_by_key("1PwErUXg6dhSOaZyByFfChsmRaSTqY0lkgjdRiUig3Xs")
        ws = self.sheet.worksheet('Job Visa Hunt')

        try:
            last_run_time_str = ws.acell('Y1').value
            if last_run_time_str:
                self.last_run_time = datetime.fromisoformat(last_run_time_str.replace("Z", "+00:00"))
            else:
                self.last_run_time = None
        except (TypeError, ValueError) as e:
            self.last_run_time = None

        self.start_time = datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        self.readable_time = datetime.fromisoformat(self.start_time.replace("Z", "+00:00")).strftime("%B %d, %Y %I:%M %p")

        headers = [
            'url_id', 'Industry', 'Company name', 'Role', 'Salary',
            'Date posted', 'Link to job', 'Role description',
            'OPEN AI SUMMARISED VERISON OF ROLE DESCRIPTION',
            'CV Revamp', 'Cover Letter', 'WHAT NEEDS TO BE SENT TO WHATSAPP GROUP'
        ]

        today_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        last_cleared = ws.acell('Z1').value

        if last_cleared != today_utc:
            ws.clear()
            ws.update('A1', [headers])
            ws.update('Z1', [[today_utc]])
            self.last_run_urls_id = []
        else:
            last_run_records = ws.get_all_records(expected_headers=headers)
            self.last_run_urls_id = [lru.get('url_id') for lru in last_run_records]

        self.new_records = [headers]


    def start_requests(self):
        url = 'https://jobvisahunt.com/'
        yield scrapy.Request(url, headers=self.headers)

    def parse(self, response):
        headers = {
            'accept': '*/*',
            'accept-language': 'en-PK,en;q=0.9',
            'content-type': 'application/json',
            'origin': 'https://jobvisahunt.com',
            'priority': 'u=1, i',
            'referer': 'https://jobvisahunt.com/',
            'sec-ch-ua': '"Chromium";v="142", "Google Chrome";v="142", "Not_A Brand";v="99"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-platform': '"Windows"',
            'sec-fetch-dest': 'empty',
            'sec-fetch-mode': 'cors',
            'sec-fetch-site': 'same-site',
            'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36',
        }

        json_data = {
            'email': 'michelleshouseholdhelpers@gmail.com',
            'password': 'Household2025.',
        }
        url = 'https://api.jobvisahunt.com/api/auth/login'
        yield scrapy.Request(url, headers=headers, method='POST', body=json.dumps(json_data), callback=self.parse_login)

    def parse_login(self, response):
        self.login_headers['authorization'] = f"Bearer {json.loads(response.text).get('token')}"
        url = 'https://jobvisahunt.com/jobs'
        yield scrapy.Request(url, headers=self.headers, callback=self.parse_job)

    def parse_job(self, response):
        params = {
            'page': '1',
            'limit': '12',
            'location': '',
            'search': '',
            'isExpired': 'false',
        }
        base_url = 'https://api.jobvisahunt.com/api/jobs'
        final_url = f"{base_url}?{urlencode(params)}"
        yield scrapy.Request(final_url, headers=self.headers, callback=self.parse_listing)

    def parse_listing(self, response):
        today = datetime.now(timezone.utc).date()
        json_load = json.loads(response.text)
        for i in json_load.get('jobs',[]):
            item = dict()
            company_name = i.get('company_name','')
            date_posted = i.get('date_posted','')
            url_id = i.get('id','')
            if date_posted:
                parsed = datetime.fromisoformat(date_posted.replace("Z", "+00:00"))
                posted_date = parsed.date()

                if posted_date != today:
                    continue

            if "nhs" in company_name.lower():
                continue

            url = f'https://api.jobvisahunt.com/api/jobs/{url_id}'

            job_post_time = datetime.fromisoformat(date_posted.replace("Z", "+00:00"))

            if self.last_run_time and job_post_time <= self.last_run_time:
                continue

            if self.last_run_urls_id and url_id in self.last_run_urls_id:
                print("Skipping already processed:", url_id)
                continue

            else:
                yield scrapy.Request(url, meta={'company_name':company_name, 'url_id':url_id}, headers=self.login_headers, callback=self.parse_detail)

        pagination = json_load.get('pagination', {})
        total_pages = int(pagination.get('totalPages', 0))
        current_page = int(pagination.get('page', 1))

        if current_page < total_pages:
            next_page = current_page + 1
            params = {
                'page': next_page,
                'limit': '12',
                'location': '',
                'search': '',
                'isExpired': 'false',
            }
            base_url = 'https://api.jobvisahunt.com/api/jobs'
            final_url = f"{base_url}?{urlencode(params)}"
            yield scrapy.Request(final_url, headers=self.headers, callback=self.parse_listing)

    def parse_detail(self, response):
        url_id = response.meta['url_id']

        json_load = json.loads(response.text)
        item = dict()
        item['url_id'] = url_id
        item['Industry'] = json_load.get('industry','')
        item['Company name'] = response.meta['company_name']
        item['Role'] = json_load.get('title','')
        item['Salary'] = json_load.get('salary_range','')

        dt = json_load.get('date_posted', '')
        if dt:
            parsed = datetime.fromisoformat(dt.replace("Z", "+00:00"))
            item['Date posted'] = parsed.strftime("%B %d, %Y %I:%M %p")

        item['Link to job'] = json_load.get('apply_link','')
        desc = json_load.get('job_overview')
        desc_html = scrapy.Selector(text=desc)
        item['Role description'] = ' '.join(desc_html.xpath('//text()').getall()).replace(',','').replace('\n','').strip()
        item['OPEN AI SUMMARISED VERISON OF ROLE DESCRIPTION'] = ''
        item['CV Revamp'] = 'https://stan.store/ThriveUK/p/get-your-uk-standard-cv-edited-within-24hrs'
        item['Cover Letter'] = 'https://stan.store/ThriveUK/p/get-your-uk-standard-cover-letter'
        item['WHAT NEEDS TO BE SENT TO WHATSAPP GROUP'] = ''
        if "apps.trac.jobs" not in item['Link to job']:
            self.new_records.append(list(item.values()))

    def spider_idle(self):
        ws = self.sheet.worksheet('Job Visa Hunt')
        ws.update('Y1', [[self.start_time]])
        ws.update('X1', [[self.readable_time]])

        headers = self.new_records[0]

        existing_data = ws.get_all_values()
        existing_rows = existing_data[1:] if len(existing_data) > 1 else []

        link_index = headers.index('Link to job')
        existing_links = {row[link_index] for row in existing_rows if len(row) > link_index}

        new_data = self.new_records[1:]
        unique_new_data = [
            row for row in new_data
            if len(row) > link_index and row[link_index] not in existing_links
        ]

        existing_links.update(row[link_index] for row in unique_new_data)

        final_values = unique_new_data + existing_rows

        if final_values:
            self.sheet.values_update(
                'Job Visa Hunt!A2',
                params={'valueInputOption': 'USER_ENTERED'},
                body={'values': final_values}
            )
