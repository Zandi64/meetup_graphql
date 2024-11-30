import requests
from requests.auth import HTTPBasicAuth
import webbrowser
import datetime


client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'

# Step 1: Set up your client ID, client secret, and redirect URI
client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'
authorization_base_url = 'https://secure.meetup.com/oauth2/authorize'
token_url = 'https://secure.meetup.com/oauth2/access'
group_urlname = 'https://www.meetup.com/volleytriemli'
event_id = '30401213'

# Step 2: Redirect the user to the authorization URL
authorization_url = f"{authorization_base_url}?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}&scope=YOUR_SCOPES"
print(f"Please go to {authorization_url} and authorize access.")

# Step 3: Get the authorization code from the callback URL

authorization_code = input('Enter the authorization code: ')

# Step 4: Exchange the authorization code for an access token
data = {
    'grant_type': 'authorization_code',
    'code': authorization_code,
    'redirect_uri': redirect_uri,
    'client_id': client_id,
    'client_secret': client_secret
}

response = requests.post(token_url, data=data)
token_response = response.json()

# Step 5: Extract the access token
access_token = token_response.get('access_token')
print(f"Access Token: {access_token}")



#'Authorization': f'Bearer {access_token}',

headers = {
    'Authorization': f'Bearer {access_token}',
    'Content-Type': 'application/json'
}

start_date = datetime.date(2024, 1, 1)
end_date = datetime.date(2024, 12, 31)

print(f"start_date: {start_date}")
print(f"end_date: {end_date}")


query = """
query($groupUrlname: String!, $startDate: String!, $endDate: String!) {
    groupByUrlname(urlname: $groupUrlname) {
        events(first: 100, after: null, input: {time: {start: $startDate, end: $endDate}}) {
            edges {
                node {
                    id
                    title
                    dateTime
                }
            }
        }
    }
}
"""

variables = {
    "groupUrlname": group_urlname,
    "startDate": start_date.isoformat(),
    "endDate": end_date.isoformat()
    }

print(f"variables: {variables}")

response = requests.post(
    'https://api.meetup.com/gql',
    json={'query': query,
    "variables": variables
    },
    headers=headers
    )
#, 'variables': variables

if response.status_code == 200:
    event_info = response.json()
    print(f"Name: {event_info}")
else:
    print(f"Query failed with status code {response.status_code}")

input('Pause: ')


