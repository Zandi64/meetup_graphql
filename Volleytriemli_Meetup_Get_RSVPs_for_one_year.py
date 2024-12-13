import requests
from requests.auth import HTTPBasicAuth
import webbrowser
import datetime
from datetime import datetime


client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'

# Step 1: Set up your client ID, client secret, and redirect URI
client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'
authorization_base_url = 'https://secure.meetup.com/oauth2/authorize'
token_url = 'https://secure.meetup.com/oauth2/access'
group_urlname = 'volleytriemli'
event_id = '304012140'


# Step 2: Redirect the user to the authorization URL
#authorization_url = f"{authorization_base_url}?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}&scope=YOUR_SCOPES"
#print(f"Please go to {authorization_url} and authorize access.")

# Step 3: Get the authorization code from the callback URL

#authorization_code = input('Enter the authorization code: ')

# Step 4: Exchange the authorization code for an access token
#data = {
#    'grant_type': 'authorization_code',
#    'code': authorization_code,
#    'redirect_uri': redirect_uri,
#    'client_id': client_id,
#    'client_secret': client_secret
#}

#response = requests.post(token_url, data=data)
#token_response = response.json()

# Step 5: Extract the access token
#access_token = token_response.get('access_token')
#print(f"Access Token: {access_token}")

def is_date_in_2024(date_str):
    # Parse the date string into a datetime object with the given format
    date = datetime.fromisoformat(date_str)
    
    # Check if the year is 2024
    return date.year == 2024

def is_date_between(start_date_str, end_date_str, check_date_str):
    # Convert strings to datetime objects
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    check_date = datetime.fromisoformat(check_date_str).replace(tzinfo=None)

    
    # Check if the check_date is between start_date and end_date
    return start_date <= check_date <= end_date



def write_messages_to_file(file_name, message):
    with open(file_name, 'a', encoding='utf-8') as file:
            file.write(message + '\n')

def create_text_block(name, count):
    text_block = f"""
    Dear {name},

    Outstanding payments CHF {count * 10}

    Thx
    Chris
    """
    return text_block

def get_events(group_urlname):
    query = """
        query($groupUrlname: String!) {
        groupByUrlname(urlname: $groupUrlname) {
            pastEvents (input: { first: 464, reverse: false }){
                count
                edges {
                    node {
                        id
                        title
                        description
                        going
                        dateTime
                    }
                }
            }
        }
    }
    """

    variables = {
        "groupUrlname": group_urlname
    }

    headers = {
        'Connection': 'keep-alive',
        'Content-Type': 'application/json'
    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        events = response.json()['data']['groupByUrlname']['pastEvents']['edges']
        return [event['node'] for event in events]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []
    


def get_rsvps(event_id):
    query = """
        query GetEventsRSVPs($eventId: ID!){
            event(id: $eventId){
                title
                going
                tickets {
                    edges {
                        node {
                            id
                            user {
                                id 
                                name
                                email
                            }
                            createdAt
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
        'Connection': 'keep-alive',
        'Content-Type': 'application/json'


    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        rsvps = response.json()['data']['event']['tickets']['edges']
        return [rsvp['node'] for rsvp in rsvps]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []
    
def aggregate_rsvps(events):
    rsvp_counts = {}
    start_date = "2023-09-01"
    end_date = "2023-12-31"

    for event in events:
        if is_date_between(start_date, end_date, event['dateTime']): 
            rsvps = get_rsvps(event['id'])
            for rsvp in rsvps:
                user_id = rsvp['user']['id']
                user_name = rsvp['user']['name']
                user_email = rsvp['user']['email'] 
                if user_id not in rsvp_counts:
                    rsvp_counts[user_id] = {'name': user_name,'email':user_email, 'count': 0}
                rsvp_counts[user_id]['count'] += 1

    return rsvp_counts


events = get_events(group_urlname)
rsvp_counts = aggregate_rsvps(events)

print(f"RSVP counts for {group_urlname} :")
rsvp_counts = dict(sorted(rsvp_counts.items(), key=lambda item: item[1]['name'].lower()))
for user_id, info in rsvp_counts.items():
    print(f"{info['name']} Email:{info['email']} (ID: {user_id}): {info['count']} RSVPs")
    #    membership_info = create_text_block(info['name'], info['count'])
    write_messages_to_file('message_file.txt', create_text_block(info['name'], info['count']))
    print(f"Message {create_text_block(info['name'], info['count'])}")

