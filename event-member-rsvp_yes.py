import requests
from requests_oauthlib import OAuth2Session
import datetime

# Replace with your Meetup API credentials
CLIENT_ID = 'your_client_id'
CLIENT_SECRET = 'your_client_secret'
REDIRECT_URI = 'your_redirect_uri'
AUTHORIZATION_BASE_URL = 'https://secure.meetup.com/oauth2/authorize'
TOKEN_URL = 'https://secure.meetup.com/oauth2/access'

# Group URL name
GROUP_URLNAME = 'myGroupName'

def get_oauth_token():
    meetup = OAuth2Session(CLIENT_ID, redirect_uri=REDIRECT_URI)
    authorization_url, state = meetup.authorization_url(AUTHORIZATION_BASE_URL)
    print(f'Please go to {authorization_url} and authorize access.')

    # Get the authorization verifier code from the callback URL
    redirect_response = input('Paste the full redirect URL here: ')
    token = meetup.fetch_token(TOKEN_URL, authorization_response=redirect_response, client_secret=CLIENT_SECRET)
    return token

def get_events(group_urlname, start_date, end_date, token):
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

    headers = {
        "Authorization": f"Bearer {token['access_token']}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        events = response.json()['data']['groupByUrlname']['events']['edges']
        return [event['node'] for event in events]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []

def get_rsvps(event_id, token):
    query = """
    query($eventId: ID!) {
        event(id: $eventId) {
            rsvps {
                edges {
                    node {
                        response
                        member {
                            id
                            name
                        }
                    }
                }
            }
        }
    }
    """

    variables = {
        "eventId": event_id
    }

    headers = {
        "Authorization": f"Bearer {token['access_token']}",
        "Content-Type": "application/json"
    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        rsvps = response.json()['data']['event']['rsvps']['edges']
        return [rsvp['node'] for rsvp in rsvps if rsvp['node']['response'] == 'yes']
    else:
        print(f"Query failed with status code {response.status_code}")
        return []

def aggregate_rsvps(events, token):
    rsvp_counts = {}

    for event in events:
        rsvps = get_rsvps(event['id'], token)
        for rsvp in rsvps:
            member_id = rsvp['member']['id']
            member_name = rsvp['member']['name']
            if member_id not in rsvp_counts:
                rsvp_counts[member_id] = {'name': member_name, 'count': 0}
            rsvp_counts[member_id]['count'] += 1

    return rsvp_counts

# Example usage
token = get_oauth_token()
start_date = datetime.date(2024, 1, 1)
end_date = datetime.date(2024, 12, 31)
events = get_events(GROUP_URLNAME, start_date, end_date, token)
rsvp_counts = aggregate_rsvps(events, token)

print(f"RSVP counts for {GROUP_URLNAME} from {start_date} to {end_date}:")
for member_id, info in rsvp_counts.items():
    print(f"{info['name']} (ID: {member_id}): {info['count']} RSVPs")
